"""Build MOPAC PM6 inputs for a route, and run them when MOPAC is installed.

What this does
--------------
For the target and every starting material of a route it generates a 3D
structure with RDKit (ETKDG + MMFF), writes a `.mop` input, and -- if a MOPAC
executable is on PATH or named in `MOPAC_EXE` -- runs it and parses the heat of
formation, HOMO, LUMO and dipole out of the `.out` file.

pKa rule (deliberate, do not relax)
-----------------------------------
A PM6 deprotonation energy is only converted to a pKa for **O-H** sites.
**N-H sites are reported as "계산 불가"** and no number is produced for them.
The semi-empirical error on an N-H deprotonation is large enough that the
resulting pKa is not usable, and the course's own PM6 work
(`MOPAC_7_structures/pka_pm6/pKa_summary.csv`) applies the same restriction.

A molecule with no O-H site at all -- imatinib is one -- is reported as
"해당 없음".

    python3 -W ignore mopac_runner.py --results runs/<name>/results.json --out runs/<name>/mopac
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from typing import Any

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem

RDLogger.DisableLog("rdApp.*")

DEFAULT_KEYWORDS = "PM6 EF PRECISE GNORM=0.1 CHARGE={charge} SINGLET"
AQUEOUS_KEYWORDS = "PM6 EF PRECISE GNORM=0.1 EPS=78.4 CHARGE={charge} SINGLET"

OH_PATTERN = Chem.MolFromSmarts("[OX2H1]")
NH_PATTERN = Chem.MolFromSmarts("[NX3;H1,H2]")


def mopac_executable() -> str | None:
    exe = os.environ.get("MOPAC_EXE")
    if exe and os.path.exists(exe):
        return exe
    for name in ("mopac", "MOPAC2016.exe", "mopac.exe"):
        found = shutil.which(name)
        if found:
            return found
    return None


def embed_3d(smiles: str) -> Chem.Mol | None:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    if AllChem.EmbedMolecule(mol, params) != 0:
        if AllChem.EmbedMolecule(mol, useRandomCoords=True, randomSeed=42) != 0:
            return None
    try:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
    except Exception:  # noqa: BLE001
        pass
    return mol


def write_mop(mol: Chem.Mol, path: str, name: str, aqueous: bool = False) -> str:
    charge = Chem.GetFormalCharge(mol)
    keywords = (AQUEOUS_KEYWORDS if aqueous else DEFAULT_KEYWORDS).format(charge=charge)
    conf = mol.GetConformer()
    lines = [keywords, name, ""]
    for atom in mol.GetAtoms():
        pos = conf.GetAtomPosition(atom.GetIdx())
        lines.append(
            f"{atom.GetSymbol():2s} {pos.x:12.6f} 1 {pos.y:12.6f} 1 {pos.z:12.6f} 1"
        )
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


_HOF_RE = re.compile(r"FINAL HEAT OF FORMATION\s*=\s*(-?\d+\.\d+)\s*KCAL")
_HOMO_RE = re.compile(r"HOMO LUMO ENERGIES \(EV\)\s*=\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)")
# The dipole lives in a four-row block (POINT-CHG., HYBRID, SUM); the number
# the report wants is the TOTAL of the SUM row.  A regex over the whole block
# matched the header instead and left the field empty on every molecule.
_DIPOLE_RE = re.compile(
    r"DIPOLE\s+X\s+Y\s+Z\s+TOTAL.*?^\s*SUM\s+\S+\s+\S+\s+\S+\s+(\d+\.\d+)\s*$",
    re.MULTILINE | re.DOTALL)
_VERSION_RE = re.compile(r"MOPAC\s+v([0-9][0-9.]*)")


def parse_out(path: str) -> dict[str, Any]:
    if not os.path.exists(path):
        return {"ok": False, "error": "no .out file produced"}
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    hof = _HOF_RE.search(text)
    homo_lumo = _HOMO_RE.search(text)
    dipole = _DIPOLE_RE.search(text)
    ok = hof is not None
    return {
        "ok": ok,
        "heat_of_formation_kcal": float(hof.group(1)) if hof else None,
        "homo_ev": float(homo_lumo.group(1)) if homo_lumo else None,
        "lumo_ev": float(homo_lumo.group(2)) if homo_lumo else None,
        "dipole_debye": float(dipole.group(1)) if dipole else None,
        # The version the numbers came from, read out of the output itself
        # rather than from whatever is on PATH now.
        "mopac_version": (m.group(1) if (m := _VERSION_RE.search(text)) else None),
        "error": None if ok else "could not find FINAL HEAT OF FORMATION in the output",
    }


def run_mopac(mop_path: str, exe: str, timeout: int = 1800) -> dict[str, Any]:
    workdir = os.path.dirname(os.path.abspath(mop_path))
    try:
        proc = subprocess.run(
            [exe, os.path.basename(mop_path)],
            cwd=workdir, capture_output=True, text=True, timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"MOPAC timed out after {timeout} s"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    out_path = os.path.splitext(mop_path)[0] + ".out"
    parsed = parse_out(out_path)
    parsed["returncode"] = proc.returncode
    parsed["out_file"] = out_path if os.path.exists(out_path) else None
    return parsed


def pka_sites(smiles: str) -> dict[str, Any]:
    """Which acidic sites may be treated, and which must not be."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {"oh_sites": [], "nh_sites": [], "verdict": "구조를 읽지 못함"}
    oh = [m[0] for m in mol.GetSubstructMatches(OH_PATTERN)]
    nh = [m[0] for m in mol.GetSubstructMatches(NH_PATTERN)]
    if oh:
        verdict = f"O–H {len(oh)}자리에 대해 PM6 pKa 계산 가능"
    elif nh:
        verdict = "계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다"
    else:
        verdict = "해당 없음 — 산성 O–H도 N–H도 없음"
    return {
        "oh_sites": oh,
        "nh_sites": nh,
        "verdict": verdict,
        "rule": ("pKa는 O–H 자리에 대해서만 계산한다. N–H 자리는 '계산 불가'로 보고한다."),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--aqueous", action="store_true",
                    help="add EPS=78.4 for an implicit water environment")
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    outdir = args.out or os.path.join(os.path.dirname(os.path.abspath(args.results)), "mopac")
    os.makedirs(outdir, exist_ok=True)

    exe = mopac_executable()
    print(f"MOPAC executable: {exe or 'not found — inputs will be written but not run'}")

    targets: list[tuple[str, str]] = [(results["name"], results["target"]["input_smiles"])]
    for route in results.get("routes", []):
        for i, sm in enumerate(route["starting_materials"]):
            targets.append((f"route{route['rank']}_sm{i + 1}", sm))

    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for name, smiles in targets:
        if smiles in seen:
            continue
        seen.add(smiles)
        # A Korean target name collapsed to `____`, so every file of the target
        # molecule had the same unreadable stem.  Non-ASCII names fall back to
        # a plain ASCII stem.
        slug = re.sub(r"[^A-Za-z0-9_.-]", "_", name)[:48]
        if not re.search(r"[A-Za-z0-9]", slug):
            slug = "target" if name == results.get("name") else f"molecule{len(rows) + 1}"
        row: dict[str, Any] = {"name": name, "smiles": smiles, "pka": pka_sites(smiles)}
        mol = embed_3d(smiles)
        if mol is None:
            row["status"] = "3D 생성 실패"
            rows.append(row)
            continue
        sdf_path = os.path.join(outdir, f"{slug}.sdf")
        writer = Chem.SDWriter(sdf_path)
        writer.write(mol)
        writer.close()
        mop_path = write_mop(mol, os.path.join(outdir, f"{slug}.mop"), name, args.aqueous)
        row["mop"] = mop_path
        row["sdf"] = sdf_path
        if exe:
            row.update(run_mopac(mop_path, exe))
            row["status"] = "완료" if row.get("ok") else f"실패: {row.get('error')}"
        else:
            row["status"] = "입력만 생성 (MOPAC 미설치)"
        rows.append(row)
        print(f"  {name:24s} {row['status']}  |  pKa: {row['pka']['verdict']}")

    versions = sorted({r.get("mopac_version") for r in rows if r.get("mopac_version")})
    summary = {
        "mopac_executable": exe,
        "mopac_version": versions[0] if len(versions) == 1 else (versions or None),
        "keywords": (AQUEOUS_KEYWORDS if args.aqueous else DEFAULT_KEYWORDS),
        "pka_rule": "O–H만 계산. N–H는 '계산 불가'. 둘 다 없으면 '해당 없음'.",
        "rows": rows,
    }
    with open(os.path.join(outdir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    cols = ["name", "smiles", "status", "heat_of_formation_kcal", "homo_ev", "lumo_ev",
            "dipole_debye"]
    with open(os.path.join(outdir, "summary.csv"), "w", encoding="utf-8") as fh:
        fh.write(",".join([*cols, "pka_verdict"]) + "\n")
        for r in rows:
            vals = ['"' + str(r.get(c, "")).replace('"', "'") + '"' for c in cols]
            vals.append('"' + r["pka"]["verdict"] + '"')
            fh.write(",".join(vals) + "\n")
    print(f"wrote {len(rows)} entries to {outdir}")


if __name__ == "__main__":
    main()
