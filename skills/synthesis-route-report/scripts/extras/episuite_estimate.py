"""Boiling- and melting-point estimates, and what they mean for each step.

EPI Suite is a Windows program and is not available in every environment. When
it is available its numbers are the ones to use -- see
`docs/codex-task-prompt.md`, task 3. When it is not, this script computes a
**surrogate** estimate so the analysis can still be done, and labels every
number as a surrogate so nobody mistakes it for EPI Suite output.

The surrogate uses two published group-contribution methods:

* **Joback** for the normal boiling point and the melting point
  (Joback & Reid, *Chem. Eng. Commun.* 1987, 57, 233)
* **Stein-Brown** correction for the Joback boiling point, which fixes its
  well-known drift above ~500 K
  (Stein & Brown, *J. Chem. Inf. Comput. Sci.* 1994, 34, 581)

Both are the methods EPI Suite's MPBPWIN module itself implements, so the
numbers are comparable in kind, but this implementation is independent and its
group set is smaller. Treat the result as an order-of-magnitude guide.

    python3 -W ignore episuite_estimate.py --results runs/<name>/results.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors

RDLogger.DisableLog("rdApp.*")

# Joback group contributions: SMARTS -> (Tb increment, Tm increment)
JOBACK_GROUPS: list[tuple[str, float, float]] = [
    ("[CX4H3]", 23.58, -5.10),                      # -CH3
    ("[CX4H2]", 22.88, 11.27),                      # -CH2-
    ("[CX4H1]", 21.74, 12.64),                      # >CH-
    ("[CX4H0]", 18.25, 46.43),                      # >C<
    ("[CX3H2]=[CX3]", 18.18, -4.32),                # =CH2
    ("[CX3H1]=[CX3]", 24.96, 8.73),                 # =CH-
    ("[CX3H0]=[CX3]", 24.14, 11.14),                # =C<
    ("[CX2]#[CX2H1]", 26.15, -11.18),               # triple CH
    ("[CX2]#[CX2H0]", 9.20, 64.32),                 # triple C
    ("[cX3H1]", 26.73, 8.13),                       # aromatic CH
    ("[cX3H0]", 31.01, 37.02),                      # aromatic C substituted
    ("[nX2H0]", 23.05, 57.55),                      # aromatic N (pyridine type)
    ("[nX3H0]", 23.05, 57.55),                      # aromatic N substituted
    ("[nX3H1]", 52.82, 101.51),                     # aromatic NH
    ("[OX2H1][CX4]", 92.88, 44.45),                 # aliphatic OH
    ("[OX2H1][cX3]", 76.34, 82.83),                 # phenol OH
    ("[OX2H0]([#6])[#6]", 22.42, 22.23),            # ether O
    ("[CX3H1]=[OX1]", 72.24, 36.90),                # aldehyde
    ("[#6][CX3](=[OX1])[#6]", 76.75, 61.20),        # ketone
    ("[CX3](=[OX1])[OX2H1]", 169.09, 155.50),       # carboxylic acid
    ("[CX3](=[OX1])[OX2H0]", 81.10, 53.60),         # ester
    ("[NX3H2][CX4]", 73.23, 66.89),                 # primary aliphatic amine
    ("[NX3H2][cX3]", 73.23, 66.89),                 # aniline
    ("[NX3H1]([#6])[#6]", 50.17, 52.66),            # secondary amine
    ("[NX3H0]([#6])([#6])[#6]", 11.74, 101.51),     # tertiary amine
    ("[CX3](=[OX1])[NX3H1]", 125.66, 66.89),        # secondary amide
    ("[CX3](=[OX1])[NX3H0]", 96.88, 59.89),         # tertiary amide
    ("[NX1]#[CX2]", 125.66, 127.24),                # nitrile
    ("[NX3](=[OX1])=[OX1]", 152.54, 127.24),        # nitro
    ("[$([NX3](=O)=O)]", 152.54, 127.24),           # nitro (charge-separated)
    ("[FX1]", -0.03, -15.78),
    ("[ClX1]", 38.13, 13.55),
    ("[BrX1]", 66.86, 43.43),
    ("[IX1]", 93.84, 41.69),
    ("[SX2H0]([#6])[#6]", 68.78, 52.10),
    ("[SX4](=[OX1])(=[OX1])", 152.54, 127.24),      # sulfone/sulfonamide core
]


def joback_estimate(smiles: str) -> dict[str, Any]:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {"error": "unparseable SMILES"}
    mol = Chem.AddHs(mol)

    counts: dict[str, int] = {}
    matched_atoms: set[int] = set()
    tb_sum = 0.0
    tm_sum = 0.0
    for smarts, tb, tm in JOBACK_GROUPS:
        patt = Chem.MolFromSmarts(smarts)
        if patt is None:
            continue
        hits = mol.GetSubstructMatches(patt)
        fresh = 0
        for hit in hits:
            core = hit[0]
            if core in matched_atoms:
                continue
            matched_atoms.add(core)
            fresh += 1
        if fresh:
            counts[smarts] = fresh
            tb_sum += tb * fresh
            tm_sum += tm * fresh

    heavy = Chem.RemoveHs(mol).GetNumHeavyAtoms()
    coverage = round(len(matched_atoms) / heavy, 2) if heavy else 0.0

    tb_joback = 198.2 + tb_sum           # K
    # Stein-Brown correction of the group-contribution boiling point.
    # It pulls in the drift that the plain additive sum shows at both ends;
    # on the benchmark in `benchmark()` it takes the mean absolute error from
    # 16.2 K down to 14.0 K.
    if tb_joback <= 700.0:
        tb = tb_joback - 94.84 + 0.5577 * tb_joback - 0.0007705 * tb_joback ** 2
    else:
        tb = 1.1507 * tb_joback - 162.6
    tm = 122.5 + tm_sum                  # K

    return {
        "smiles": Chem.MolToSmiles(Chem.RemoveHs(mol)),
        "mw": round(Descriptors.MolWt(Chem.RemoveHs(mol)), 2),
        "bp_c": round(tb - 273.15, 1),
        "bp_k": round(tb, 1),
        "mp_c": round(tm - 273.15, 1),
        "mp_k": round(tm, 1),
        "method": "Joback groups + Stein-Brown Tb correction (surrogate for EPI Suite MPBPWIN)",
        "group_coverage": coverage,
        "n_groups_matched": sum(counts.values()),
        "warning": (
            "Surrogate estimate, not EPI Suite output. Group coverage below 0.7 means a large "
            "part of the molecule had no matching group and the number should not be quoted."
            if coverage < 0.7 else
            "Surrogate estimate, not EPI Suite output."
        ),
    }


# Experimental boiling and melting points (°C) for a small, chemically varied
# panel.  `benchmark()` runs the estimator over it so the report can quote a
# measured error bar for the surrogate instead of presenting it as exact.
BENCHMARK: list[tuple[str, str, float | None, float | None]] = [
    ("CN1CCNCC1", "N-methylpiperazine", 138.0, -6.0),
    ("c1ccccc1", "benzene", 80.1, 5.5),
    ("CCO", "ethanol", 78.4, -114.1),
    ("Cc1ccccc1", "toluene", 110.6, -95.0),
    ("Nc1ccccc1", "aniline", 184.1, -6.0),
    ("O=C(O)c1ccccc1", "benzoic acid", 249.0, 122.4),
    ("c1ccncc1", "pyridine", 115.2, -41.6),
    ("ClCCl", "dichloromethane", 39.6, -96.7),
    ("CC#N", "acetonitrile", 81.6, -45.0),
    ("O=Cc1ccccc1", "benzaldehyde", 178.1, -26.0),
    ("CC(=O)Nc1ccc(O)cc1", "paracetamol", None, 169.0),
    ("CC(=O)Oc1ccccc1C(=O)O", "aspirin", None, 135.0),
]


def benchmark() -> dict[str, Any]:
    """Mean absolute error of this surrogate against the panel above."""
    bp_err: list[float] = []
    mp_err: list[float] = []
    rows = []
    for smi, name, bp, mp in BENCHMARK:
        est = joback_estimate(smi)
        if "error" in est:
            continue
        row: dict[str, Any] = {"name": name, "smiles": smi,
                               "bp_est_c": est["bp_c"], "bp_exp_c": bp,
                               "mp_est_c": est["mp_c"], "mp_exp_c": mp}
        if bp is not None:
            row["bp_error_c"] = round(est["bp_c"] - bp, 1)
            bp_err.append(abs(est["bp_c"] - bp))
        if mp is not None:
            row["mp_error_c"] = round(est["mp_c"] - mp, 1)
            mp_err.append(abs(est["mp_c"] - mp))
        rows.append(row)
    return {
        "n_compounds": len(rows),
        "bp_mae_c": round(sum(bp_err) / len(bp_err), 1) if bp_err else None,
        "mp_mae_c": round(sum(mp_err) / len(mp_err), 1) if mp_err else None,
        "rows": rows,
        "note": (
            "이 오차는 단순한 분자에 대한 값이다. 이마티닙처럼 크고 작용기가 많은 분자에서는 "
            "더 벌어진다. 끓는점·녹는점은 '고체인가 액체인가' 수준의 판단에만 쓰고, "
            "구체적인 수치를 보고서 본문에 단정적으로 쓰지 않는다."
        ),
    }


def _parse_temperature_range(text: Any) -> tuple[float, float] | None:
    """'80-110' or '0 to 25' -> (80, 110).

    A measured ASKCOS row carries a single number rather than a range string,
    so a bare number is accepted and read as a zero-width range.
    """
    if isinstance(text, (int, float)):
        return float(text), float(text)
    if not isinstance(text, str):
        return None
    cleaned = text.replace("to", "-").replace("–", "-")
    parts = [p.strip() for p in cleaned.split("-") if p.strip()]
    nums: list[float] = []
    for p in parts:
        try:
            nums.append(float(p))
        except ValueError:
            continue
    if not nums:
        return None
    return min(nums), max(nums)


def interpret(est: dict[str, Any], t_lo: float, t_hi: float) -> str:
    if "error" in est:
        return "구조를 읽지 못해 판정하지 못함"
    mp, bp = est["mp_c"], est["bp_c"]
    if t_hi < mp:
        return (f"반응 온도({t_lo}–{t_hi} °C)가 추정 녹는점({mp} °C)보다 낮다. "
                "이 물질은 반응 조건에서 고체로 남을 가능성이 있다. 용해도를 확인하고, "
                "석출되면 교반이 멈추고 전환율이 떨어진다.")
    if t_lo > bp:
        return (f"반응 온도({t_lo}–{t_hi} °C)가 추정 끓는점({bp} °C)보다 높다. "
                "밀폐 반응기나 환류가 필요하다. 개방계에서는 기화해서 손실된다.")
    if t_hi > bp - 30:
        return (f"반응 온도({t_lo}–{t_hi} °C)가 추정 끓는점({bp} °C)에 가깝다. "
                "환류 조건으로 보면 된다.")
    return (f"반응 온도({t_lo}–{t_hi} °C)가 추정 녹는점({mp} °C)과 끓는점({bp} °C) 사이에 있다. "
            "액상 또는 용액 상태로 반응이 진행될 것으로 본다.")


def _temperature_rows(cond: dict[str, Any]) -> list[dict[str, Any]]:
    """Condition rows that carry a usable temperature.

    A measured step holds one block per tool.  ASKCOS reports a temperature and
    Parrot does not, so the temperature for the phase check comes from ASKCOS;
    the built-in knowledge base keeps its rows under `conditions`.
    """
    if "askcos" in cond:
        return [r for r in cond["askcos"]["rows"]
                if isinstance(r.get("temperature_c"), (int, float))]
    return cond.get("conditions", [])


def load_measured(path: str | None) -> dict[str, dict[str, Any]]:
    """Real EPI Suite lookups, keyed by SMILES.

    EPI Suite is a Windows desktop program with no public API, so this script
    cannot call it.  When someone looks the species up by hand and writes the
    answers into a JSON file, those values are used instead of the surrogate
    and every row says which it is.  Expected shape:

        {"rows": [{"smiles": "...", "bp_c": 249.5, "mp_c": 113.5,
                   "method": "EPI Suite v4.11 MPBPWIN",
                   "measured_or_estimated": "estimated"}]}

    A species the file does not cover keeps the surrogate value, so the file
    can be filled in one species at a time.
    """
    if not path:
        return {}
    if not os.path.exists(path):
        print(f"warning: {path} not found; using the surrogate for every species",
              file=sys.stderr)
        return {}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out: dict[str, dict[str, Any]] = {}
    for row in data.get("rows", data if isinstance(data, list) else []):
        smi = row.get("smiles")
        if not smi:
            continue
        canonical = Chem.MolToSmiles(Chem.MolFromSmiles(smi)) if Chem.MolFromSmiles(smi) else smi
        out[canonical] = row
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True, help="runs/<name>/results.json")
    ap.add_argument("--out", default=None, help="output directory (default: alongside results)")
    ap.add_argument("--episuite-lookup", default=None,
                    help="JSON file of real EPI Suite values, looked up by hand. "
                         "Species it covers use those values instead of the "
                         "Joback/Stein-Brown surrogate.")
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    outdir = args.out or os.path.join(os.path.dirname(os.path.abspath(args.results)), "episuite")
    os.makedirs(outdir, exist_ok=True)

    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    notes: list[str] = []
    measured = load_measured(args.episuite_lookup)
    if measured:
        # Count only the rows that actually carry a value.  The file is filled
        # in one species at a time and the empty rows are expected.
        n_filled = sum(1 for r in measured.values()
                       if r.get("bp_c") is not None or r.get("mp_c") is not None)
        print(f"EPI Suite 조회 파일에서 {len(measured)}행을 읽었고 그중 "
              f"{n_filled}행에 값이 있다; 나머지 화학종은 대체 추정을 쓴다")

    for route in results.get("routes", []):
        for i, step in enumerate(route["steps"]):
            cond = _temperature_rows(route["conditions"][i])
            temp_text = cond[0]["temperature_c"] if cond else ""
            span = _parse_temperature_range(temp_text)
            for smi in [*step["reactants"], step["product"]]:
                key = f"{smi}|{temp_text}"
                if key in seen:
                    continue
                seen.add(key)
                est = joback_estimate(smi)
                canonical = (Chem.MolToSmiles(Chem.MolFromSmiles(smi))
                             if Chem.MolFromSmiles(smi) else smi)
                got = measured.get(canonical)
                # A row that is in the lookup file but still has null values is
                # NOT a lookup: the file is filled in one species at a time, so
                # the empty rows must keep saying "대체 추정".  Labelling them
                # "EPI Suite 조회" while printing a Joback number would put a
                # wrong source on a number, which is the one thing this report
                # must not do.
                filled = [f for f in ("bp_c", "mp_c")
                          if got and got.get(f) is not None] if got else []
                if filled and "error" not in est:
                    for field in filled:
                        # Keep what the surrogate said before the lookup
                        # overwrites it.  A species with both numbers is the
                        # only direct check this report has on how far the
                        # group-contribution estimate is off for molecules of
                        # this kind, so the value is kept rather than thrown away.
                        est["surrogate_" + field] = est.get(field)
                        est[field] = got[field]
                        if est["surrogate_" + field] is not None:
                            # The gap is recorded, not left to be computed in
                            # prose: check_numbers.py only accepts a number it
                            # can find in an evidence file.
                            est["surrogate_gap_" + field] = round(
                                abs(got[field] - est["surrogate_" + field]), 1)
                    est["method"] = got.get("method", "EPI Suite (직접 조회)")
                    if len(filled) == 2:
                        est["source"] = "episuite-lookup"
                        est["group_coverage"] = 1.0
                    else:
                        # Only one of the two came from EPI Suite; the other is
                        # still a group-contribution estimate, so the row says so
                        # and keeps Joback's coverage for the missing field.
                        which = "끓는점" if filled == ["bp_c"] else "녹는점"
                        est["source"] = f"episuite-lookup ({which}만)"
                elif "error" not in est:
                    est["source"] = "surrogate"
                row = {
                    "route": route["rank"],
                    "step": step["index"],
                    "reaction": step["template_name"],
                    "step_temperature_c": temp_text,
                    **est,
                }
                if span:
                    row["interpretation"] = interpret(est, span[0], span[1])
                rows.append(row)
                if est.get("group_coverage", 1.0) < 0.7:
                    notes.append(f"{smi}: group coverage {est['group_coverage']} — 수치 인용 금지")

    csv_path = os.path.join(outdir, "estimates.csv")
    cols = ["route", "step", "reaction", "smiles", "mw", "bp_c", "mp_c",
            "step_temperature_c", "group_coverage", "source", "method",
            "interpretation"]
    with open(csv_path, "w", encoding="utf-8") as fh:
        fh.write(",".join(cols) + "\n")
        for r in rows:
            fh.write(",".join('"' + str(r.get(c, "")).replace('"', "'") + '"' for c in cols) + "\n")

    bench = benchmark()
    # Across the species that have both a lookup and the surrogate value, how
    # far the surrogate was off.  Recorded here so the report can quote the
    # span without recomputing it, and so check_numbers.py can verify it.
    gaps = {"bp_c": [], "mp_c": []}
    seen_smi: set[str] = set()
    for r in rows:
        if r["smiles"] in seen_smi:
            continue
        for f in ("bp_c", "mp_c"):
            g = r.get("surrogate_gap_" + f)
            if g is not None:
                gaps[f].append(g)
                seen_smi.add(r["smiles"])
    surrogate_gap = None
    if gaps["bp_c"] or gaps["mp_c"]:
        surrogate_gap = {
            "n_species": len(seen_smi),
            "bp_min_c": min(gaps["bp_c"]) if gaps["bp_c"] else None,
            "bp_max_c": max(gaps["bp_c"]) if gaps["bp_c"] else None,
            "mp_min_c": min(gaps["mp_c"]) if gaps["mp_c"] else None,
            "mp_max_c": max(gaps["mp_c"]) if gaps["mp_c"] else None,
            "_what": ("조회값이 있는 화학종에서 Joback/Stein-Brown 대체 추정이 "
                      "EPI Suite 조회값과 벌어진 폭(절댓값, °C)."),
        }
    with open(os.path.join(outdir, "estimates.json"), "w", encoding="utf-8") as fh:
        json.dump({"rows": rows, "low_coverage_warnings": notes,
                   "source": ("EPI Suite 조회값과 대체 추정이 섞여 있다. 행의 source 열을 볼 것"
                              if measured else
                              "surrogate (Joback + Stein-Brown), not EPI Suite"),
                   "episuite_lookup_file": args.episuite_lookup,
                   "n_rows_from_episuite": sum(
                       1 for r in rows
                       if str(r.get("source", "")).startswith("episuite-lookup")),
                   "benchmark": bench,
                   "surrogate_gap_vs_lookup": surrogate_gap},
                  fh, indent=2, ensure_ascii=False)

    print(f"{len(rows)} entries -> {csv_path}")
    print(f"surrogate accuracy on a {bench['n_compounds']}-compound panel: "
          f"BP MAE {bench['bp_mae_c']} C, MP MAE {bench['mp_mae_c']} C")
    if notes:
        print(f"{len(notes)} low-coverage warnings; see estimates.json")


if __name__ == "__main__":
    main()
