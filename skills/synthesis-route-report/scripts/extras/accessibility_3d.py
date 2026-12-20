"""3D structures and reactive-site accessibility.

For each step of a route this picks the atoms that actually form the new bond,
builds a 3D conformer, and measures how exposed those atoms are. The output is
a set of `.sdf` files that open directly in Jmol or Discovery Studio Visualizer
plus a table of numbers the report can argue from.

Two measures, because they fail in different ways:

* **Neighbour count** -- heavy atoms within 5 A of the reactive atom. Cheap and
  easy to explain, but it counts the atom's own ring as crowding.
* **Free SASA fraction** -- the atom's solvent-accessible surface area divided
  by the area it would have in isolation. This is the one to quote; below about
  0.25 the site is genuinely buried.

Both are computed on a single MMFF-minimised conformer, which is the main
limitation: a flexible molecule may present the site very differently in the
conformer that actually reacts. The table says so for every row.

    python3 -W ignore accessibility_3d.py --results runs/<name>/results.json --out runs/<name>/geometry
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
from typing import Any

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, rdFreeSASA

RDLogger.DisableLog("rdApp.*")

N_CONFORMERS = 8
RADIUS_A = 5.0

# ASCII stems for the .sdf file names, so the files are easy to type and open
# in a viewer on any locale.
ROLE_SLUG = {"친핵체": "nucleophile", "친전자체": "electrophile"}

# Reactive-site patterns, keyed by reaction class. The first matching atom of
# each pattern is the atom that forms the new bond.
NUCLEOPHILE_PATTERNS = {
    "snar": ["[NX3;H1,H2][cX3]", "[NX3;H1,H2]"],
    "buchwald_hartwig": ["[NX3;H1,H2][cX3]", "[NX3;H1,H2]"],
    "amide_coupling": ["[NX3;H1,H2]"],
    "schotten_baumann": ["[NX3;H1,H2]"],
    "n_alkylation": ["[NX3;H0,H1,H2;!$(NC=O)]"],
    "reductive_amination": ["[NX3;H1,H2]"],
    "williamson": ["[OX2H1]"],
    "sulfonamide": ["[NX3;H1,H2]"],
    "n_arylation": ["[nX3H1]", "[NX3;H1,H2]"],
}
ELECTROPHILE_PATTERNS = {
    "snar": ["[cX3]([F,Cl,Br,I])[n,c]", "[cX3][F,Cl,Br,I]"],
    "buchwald_hartwig": ["[cX3][Br,I,Cl]"],
    "amide_coupling": ["[CX3](=[OX1])[OX2H1]", "[CX3](=[OX1])"],
    "schotten_baumann": ["[CX3](=[OX1])[Cl]", "[CX3](=[OX1])"],
    "n_alkylation": ["[CX4][Br,Cl,I]"],
    "reductive_amination": ["[CX3H1]=[OX1]"],
    "williamson": ["[CX4][Br,Cl,I]"],
    "sulfonamide": ["[SX4](=[OX1])(=[OX1])[Cl]"],
    "suzuki": ["[cX3][Br,I,Cl]"],
    "n_arylation": ["[cX3][F,Cl,Br,I]"],
}


def embed(smiles: str) -> Chem.Mol | None:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 0xBEEF
    ids = AllChem.EmbedMultipleConfs(mol, numConfs=N_CONFORMERS, params=params)
    if not ids:
        if AllChem.EmbedMolecule(mol, useRandomCoords=True, randomSeed=0xBEEF) != 0:
            return None
        ids = [0]
    try:
        energies = AllChem.MMFFOptimizeMoleculeConfs(mol, maxIters=2000)
        best = min(range(len(energies)), key=lambda i: energies[i][1])
    except Exception:  # noqa: BLE001
        best = 0
    keep = mol.GetConformer(list(ids)[best] if best < len(list(ids)) else 0)
    out = Chem.Mol(mol)
    out.RemoveAllConformers()
    out.AddConformer(Chem.Conformer(keep), assignId=True)
    return out


def find_site(mol: Chem.Mol, patterns: list[str]) -> int | None:
    found = find_site_with_pattern(mol, patterns)
    return None if found is None else found[0]


def find_site_with_pattern(mol: Chem.Mol, patterns: list[str]) -> tuple[int, str] | None:
    for smarts in patterns:
        patt = Chem.MolFromSmarts(smarts)
        if patt is None:
            continue
        hits = mol.GetSubstructMatches(patt)
        if hits:
            return hits[0][0], smarts
    return None


def neighbours_within(mol: Chem.Mol, idx: int, radius: float = RADIUS_A) -> int:
    conf = mol.GetConformer()
    origin = conf.GetAtomPosition(idx)
    count = 0
    for atom in mol.GetAtoms():
        if atom.GetIdx() == idx or atom.GetAtomicNum() == 1:
            continue
        p = conf.GetAtomPosition(atom.GetIdx())
        d = math.dist((origin.x, origin.y, origin.z), (p.x, p.y, p.z))
        if d <= radius:
            count += 1
    return count


def free_sasa_fraction(mol: Chem.Mol, idx: int) -> tuple[float | None, float | None]:
    """(absolute SASA of the atom, fraction of its isolated-sphere area)."""
    try:
        radii = rdFreeSASA.classifyAtoms(mol)
        rdFreeSASA.CalcSASA(mol, radii)
        atom = mol.GetAtomWithIdx(idx)
        sasa = float(atom.GetProp("SASA")) if atom.HasProp("SASA") else None
        if sasa is None:
            return None, None
        r = radii[idx] + 1.4           # atom radius + probe
        isolated = 4.0 * math.pi * r * r
        return round(sasa, 2), round(sasa / isolated, 3) if isolated else None
    except Exception:  # noqa: BLE001
        return None, None


# Minimal reference molecule for each reactive-site pattern. The reference is
# the same functional group with nothing around it, so the ratio of the two
# SASA values isolates the crowding the rest of the molecule adds.
#
# An absolute SASA fraction is useless here: even the nitrogen of ammonia, as
# exposed as a nitrogen gets, covers only 0.21 of its isolated sphere, because
# its own bonded neighbours occlude the rest. Measured against aniline, a
# 2,6-diisopropylaniline nitrogen drops to 0.81, which is the signal we want.
REFERENCE_MODELS: dict[str, tuple[str, str]] = {
    "[NX3;H1,H2][cX3]": ("Nc1ccccc1", "[NX3;H2][cX3]"),
    "[NX3;H2][cX3]": ("Nc1ccccc1", "[NX3;H2][cX3]"),
    "[NX3;H1,H2]": ("CN", "[NX3;H2]"),
    "[NX3;H0,H1,H2;!$(NC=O)]": ("CNC", "[NX3;H1]"),
    "[nX3H1]": ("c1cc[nH]c1", "[nX3H1]"),
    "[OX2H1]": ("CCO", "[OX2H1]"),
    "[cX3]([F,Cl,Br,I])[n,c]": ("Clc1ccccn1", "[cX3][Cl]"),
    "[cX3][F,Cl,Br,I]": ("Clc1ccccc1", "[cX3][Cl]"),
    "[cX3][Br,I,Cl]": ("Brc1ccccc1", "[cX3][Br]"),
    "[CX3](=[OX1])[OX2H1]": ("CC(=O)O", "[CX3](=[OX1])[OX2H1]"),
    "[CX3](=[OX1])[Cl]": ("CC(=O)Cl", "[CX3](=[OX1])[Cl]"),
    "[CX3](=[OX1])": ("CC(=O)C", "[CX3](=[OX1])"),
    "[CX4][Br,Cl,I]": ("CCBr", "[CX4][Br]"),
    "[CX3H1]=[OX1]": ("CC=O", "[CX3H1]=[OX1]"),
    "[SX4](=[OX1])(=[OX1])[Cl]": ("CS(=O)(=O)Cl", "[SX4](=[OX1])(=[OX1])[Cl]"),
}

_REF_CACHE: dict[str, float | None] = {}


def reference_sasa(pattern: str) -> float | None:
    """SASA of the reactive atom in the bare reference molecule."""
    if pattern in _REF_CACHE:
        return _REF_CACHE[pattern]
    spec = REFERENCE_MODELS.get(pattern)
    if spec is None:
        _REF_CACHE[pattern] = None
        return None
    ref_smiles, ref_smarts = spec
    mol = embed(ref_smiles)
    value: float | None = None
    if mol is not None:
        idx = find_site(mol, [ref_smarts])
        if idx is not None:
            value, _ = free_sasa_fraction(mol, idx)
    _REF_CACHE[pattern] = value
    return value


def describe(relative: float | None, fraction: float | None, neighbours: int) -> str:
    if relative is None:
        if fraction is None:
            return "SASA 계산 실패 — 이웃 원자 수만으로 판단"
        return (f"기준 모델을 만들지 못해 상대 노출도를 내지 못함. "
                f"5 Å 이내 중원자 {neighbours}개만 참고한다.")
    if relative >= 0.90:
        return "노출됨. 같은 작용기의 기준 분자와 차이가 거의 없다."
    if relative >= 0.70:
        return "부분적으로 가려짐. 반응은 되지만 온도나 시간을 더 줘야 할 수 있다."
    return "묻혀 있음. 입체 장애가 전환율을 제한할 가능성이 크다."


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    outdir = args.out or os.path.join(os.path.dirname(os.path.abspath(args.results)), "geometry")
    os.makedirs(outdir, exist_ok=True)

    rows: list[dict[str, Any]] = []
    for route in results.get("routes", []):
        for step in route["steps"]:
            rxn_class = step["rxn_class"]
            roles = [
                ("친핵체", NUCLEOPHILE_PATTERNS.get(rxn_class)),
                ("친전자체", ELECTROPHILE_PATTERNS.get(rxn_class)),
            ]
            for role, patterns in roles:
                if not patterns:
                    continue
                for reactant in step["reactants"]:
                    mol = embed(reactant)
                    if mol is None:
                        continue
                    found = find_site_with_pattern(mol, patterns)
                    if found is None:
                        continue
                    idx, matched_pattern = found
                    n = neighbours_within(mol, idx)
                    sasa, fraction = free_sasa_fraction(mol, idx)
                    ref = reference_sasa(matched_pattern)
                    relative = (round(sasa / ref, 3)
                                if sasa is not None and ref not in (None, 0) else None)

                    # The .sdf holds the very conformer the numbers above were
                    # measured on, so a viewer (Jmol, Discovery Studio
                    # Visualizer) shows the structure the table argues from and
                    # not a fresh embedding.  The file name is ASCII: a Korean
                    # role name came out of re.sub as `r1_s1______`.
                    slug = re.sub(r"[^A-Za-z0-9]", "_",
                                  f"route{route['rank']}_step{step['index']}_"
                                  f"{ROLE_SLUG.get(role, role)}")[:48]
                    sdf = os.path.join(outdir, f"{slug}.sdf")
                    mol.SetProp("_Name", f"route{route['rank']} step{step['index']} {role}")
                    # Both numberings: RDKit counts atoms from 0, while
                    # Discovery Studio Visualizer and Jmol label them from 1.
                    mol.SetProp("reactive_atom_index", str(idx))
                    mol.SetProp("reactive_atom_number_1based", str(idx + 1))
                    mol.SetProp("reactive_atom_element", mol.GetAtomWithIdx(idx).GetSymbol())
                    mol.SetProp("reactive_atom_label",
                                f"{mol.GetAtomWithIdx(idx).GetSymbol()}{idx + 1}")
                    mol.SetProp("role", role)
                    mol.SetProp("sasa_A2", "" if sasa is None else str(sasa))
                    mol.SetProp("relative_accessibility",
                                "" if relative is None else str(relative))
                    mol.SetProp("conformer_method",
                                "ETKDGv3 randomSeed=0xBEEF + MMFF (lowest of "
                                f"{N_CONFORMERS})")
                    writer = Chem.SDWriter(sdf)
                    writer.write(mol)
                    writer.close()
                    rows.append({
                        "route": route["rank"],
                        "step": step["index"],
                        "reaction": step["template_name"],
                        "role": role,
                        "molecule": reactant,
                        "reactive_atom_index": idx,
                        "element": mol.GetAtomWithIdx(idx).GetSymbol(),
                        "neighbours_within_5A": n,
                        "sasa_A2": sasa,
                        "free_sasa_fraction": fraction,
                        "reference_sasa_A2": ref,
                        "relative_accessibility": relative,
                        "interpretation": describe(relative, fraction, n),
                        "sdf": os.path.relpath(sdf, outdir),
                    })
                    break

    cols = ["route", "step", "reaction", "role", "molecule", "reactive_atom_index", "element",
            "neighbours_within_5A", "sasa_A2", "reference_sasa_A2",
            "relative_accessibility", "interpretation", "sdf"]
    with open(os.path.join(outdir, "accessibility.csv"), "w", encoding="utf-8") as fh:
        fh.write(",".join(cols) + "\n")
        for r in rows:
            fh.write(",".join('"' + str(r.get(c, "")).replace('"', "'") + '"' for c in cols) + "\n")
    with open(os.path.join(outdir, "accessibility.json"), "w", encoding="utf-8") as fh:
        json.dump({
            "rows": rows,
            "method": (
                f"ETKDGv3로 입체배座 {N_CONFORMERS}개를 만들고 MMFF로 최소화한 뒤 "
                "가장 낮은 에너지 구조 하나에서 측정"
            ),
            "measure": (
                "상대 노출도 = (분자 내 반응점 SASA) / (반응점의 2결합 환경만 남긴 기준 모델에서의 SASA). "
                "절대 SASA 비율은 암모니아조차 0.21이라 의미가 없어서 쓰지 않는다."
            ),
            "limitation": (
                "단일 입체배좌 기준이다. 유연한 분자는 실제로 반응하는 배좌에서 "
                "반응점 노출도가 크게 달라질 수 있다. 절대값보다 분자 간 비교로 읽어야 한다."
            ),
            "how_to_view": (
                "각 .sdf는 표의 SASA를 잰 바로 그 입체배좌다. Jmol이나 Discovery Studio "
                "Visualizer로 열고 reactive_atom_number_1based 번호의 원자를 spacefill로 "
                "표시하면 가려진 정도를 눈으로 확인할 수 있다. 파일 안에 "
                "reactive_atom_label(예: N6)과 conformer_method가 속성으로 들어 있다."
            ),
        }, fh, indent=2, ensure_ascii=False)

    print(f"{len(rows)} reactive sites -> {outdir}")
    for r in rows:
        print(f"  route{r['route']} step{r['step']} {r['role']}: {r['element']} "
              f"이웃 {r['neighbours_within_5A']}개, 상대 노출도 {r['relative_accessibility']} "
              f"-> {r['interpretation']}")


if __name__ == "__main__":
    main()
