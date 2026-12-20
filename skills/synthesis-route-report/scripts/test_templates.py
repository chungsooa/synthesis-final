"""Regression tests for the retro template library and the planner.

Run with:  python3 -W ignore skills/synthesis-route-report/scripts/test_templates.py

Checks
------
1. every template parses as an RDKit reaction;
2. no template emits an atom list / recursive SMARTS on its reactant side --
   rdchiral silently turns those into dummy `*` atoms, which was a real bug in
   an earlier revision of this library;
3. applying every template to a panel of probe molecules never yields a
   fragment that contains a dummy atom or that fails to parse;
4. the planner reproduces the published route for three reference drugs.
"""

from __future__ import annotations

import json
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "retro"))

from rdkit import Chem, RDLogger  # noqa: E402
from rdkit.Chem import AllChem  # noqa: E402
from rdchiral.main import rdchiralRunText  # noqa: E402

import planner  # noqa: E402
from templates import TEMPLATES  # noqa: E402

RDLogger.DisableLog("rdApp.*")

PROBES = [
    "CC(=O)Nc1ccc(O)cc1",
    "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1",
    "C=CC(=O)Nc1cc(Nc2nccc(-c3cn(C)c4ccccc34)n2)c(OC)cc1N(C)CCN(C)C",
    "Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1",
    "CC(C)Cc1ccc(C(C)C(=O)O)cc1",
    "COc1ccc2cc(C(C)C(=O)O)ccc2c1",
    "O=C(O)c1ccccc1OC(C)=O",
    "CN1CCC[C@H]1c1cccnc1",
    "Clc1ccccc1-c1nnc2n1-c1ccc(Cl)cc1C(c1ccccc1)=NC2",
    "CCOC(=O)c1ccc(N)cc1",
]

FAILURES: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILURES.append(msg)


def test_parse() -> None:
    for t in TEMPLATES:
        rxn = None
        try:
            rxn = AllChem.ReactionFromSmarts(t["smarts"])
        except Exception as exc:  # noqa: BLE001
            check(False, f"{t['name']}: raised {exc}")
        check(rxn is not None, f"{t['name']}: does not parse")
        check("rxn_class" in t and t["rxn_class"], f"{t['name']}: no rxn_class")
        check(0.0 < t["reliability"] <= 1.0, f"{t['name']}: reliability out of range")
        check(bool(t.get("note")) and bool(t.get("refs")), f"{t['name']}: missing note/refs")


def test_no_reactant_side_atom_lists() -> None:
    for t in TEMPLATES:
        rhs = t["smarts"].split(">>")[1]
        check(
            re.search(r"\[[^\]]*,[^\]]*\]", rhs) is None,
            f"{t['name']}: atom list on reactant side -> rdchiral emits dummy atoms",
        )
        check("$(" not in rhs, f"{t['name']}: recursive SMARTS on reactant side")


def test_products_are_real_molecules() -> None:
    applied = 0
    for t in TEMPLATES:
        for probe in PROBES:
            try:
                results = rdchiralRunText(t["smarts"], probe)
            except Exception:  # noqa: BLE001
                continue
            for res in results:
                applied += 1
                for frag in res.split("."):
                    mol = Chem.MolFromSmiles(frag)
                    check(mol is not None, f"{t['name']}: unparseable fragment {frag!r}")
                    if mol is not None:
                        check(
                            not any(a.GetAtomicNum() == 0 for a in mol.GetAtoms()),
                            f"{t['name']}: dummy atom in {frag!r} (from {probe[:30]})",
                        )
    check(applied > 40, f"only {applied} template applications fired across the probe panel")
    print(f"  template applications exercised: {applied}")


REFERENCE_ROUTES = {
    # name: (SMILES, template names that must appear in at least one route)
    "imatinib": (
        "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1",
        {"SNAr on chloropyrimidine / chloroazine", "Amide coupling (acid + amine)"},
    ),
    "celecoxib": (
        "Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1",
        {"Pyrazole ring synthesis (hydrazine + 1,3-diketone)"},
    ),
    "osimertinib": (
        "C=CC(=O)Nc1cc(Nc2nccc(-c3cn(C)c4ccccc34)n2)c(OC)cc1N(C)CCN(C)C",
        {"SNAr on chloropyrimidine / chloroazine"},
    ),
}

# Reaction classes that any sensible osimertinib route has to contain: the
# 2-anilinopyrimidine is made by SNAr, the indole is attached by a C-C or
# Friedel-Crafts coupling, and the diamine side chain by a second SNAr.
OSIMERTINIB_REQUIRED_CLASSES = {"snar"}
OSIMERTINIB_COUPLING_CLASSES = {"suzuki", "friedel_crafts_heteroaryl"}


def test_reference_routes() -> None:
    for name, (smi, must_have) in REFERENCE_ROUTES.items():
        depth = 7 if name == "osimertinib" else 6
        res = planner.plan(smi, max_depth=depth, max_routes=8, max_expansions=25000)
        check(res["search"]["solved"], f"{name}: planner found no route")
        if not res["routes"]:
            print(f"  {name}: unsolved")
            continue
        found = {s["template_name"] for r in res["routes"] for s in r["steps"]}
        missing = must_have - found
        check(not missing, f"{name}: no route uses {sorted(missing)}")
        if name == "osimertinib":
            classes = {s["rxn_class"] for r in res["routes"] for s in r["steps"]}
            check(
                OSIMERTINIB_REQUIRED_CLASSES <= classes,
                "osimertinib: no SNAr disconnection found",
            )
            check(
                bool(OSIMERTINIB_COUPLING_CLASSES & classes),
                "osimertinib: the indole is never attached by a C-C coupling",
            )
        print(f"  {name}: {len(res['routes'])} routes, best = {res['routes'][0]['n_steps']} steps")


def test_unsolvable_is_reported_not_faked() -> None:
    taxol = ("CC(=O)OC1C(=O)C2(C)C(O)CC3OCC3(OC(C)=O)C2C(OC(=O)c2ccccc2)C2(O)CC("
             "OC(=O)C(O)C(NC(=O)c3ccccc3)c3ccccc3)C(C)=C1C2(C)C")
    res = planner.plan(taxol, max_depth=4, max_routes=3, max_expansions=3000)
    check(res["search"]["solved"] is False, "paclitaxel unexpectedly 'solved' by the offline planner")
    check(res["routes"] == [], "paclitaxel returned routes it should not have")
    print("  paclitaxel correctly reported as unsolved")


def test_applicability_gate_binds_every_yield_model() -> None:
    """Both yield models must refuse a reaction outside the training grid.

    This exists because the gate was once wired to the DRFP model only, and
    Yield-BERT went on returning a confident number for an amide coupling --
    a reaction class it was never trained on.  An ungated model is worse than
    no model, because the number looks like the gated ones.
    """
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "yields"))
    try:
        from yields import predict as P  # type: ignore
    except ImportError:
        import predict as P  # type: ignore

    out_of_domain = {
        "reaction_smiles": ("CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N"
                            ">>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N"),
        "rxn_class": "amide_coupling",
        "reactants": ["CN1CCN(Cc2ccc(C(=O)O)cc2)CC1", "Cc1ccc(N)cc1N"],
        "product": "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N",
    }
    res = P.predict_step(out_of_domain)
    for est in res["estimates"]:
        if est["source"] == "reaction-class prior":
            continue
        check(est.get("value_percent") is None,
              f"{est['source']} returned a number for an out-of-domain reaction")
        check(est.get("in_applicability_domain") is False,
              f"{est['source']} claims an out-of-domain reaction is in domain")
    check(res["headline_source"] == "reaction-class prior",
          f"headline fell back to {res['headline_source']}, not the class prior")
    n_models = sum(1 for e in res["estimates"] if e["source"] != "reaction-class prior")
    print(f"  {n_models} model estimate(s) correctly withheld; "
          f"headline = {res['headline_source']}")


def test_measured_run_is_read_not_invented() -> None:
    """The committed real-tool output must load, and keep its own numbers.

    The measured loader is the one place where a number can silently come from
    the wrong file, so this checks the values against the raw files rather than
    against a copy of them: the route's reactions against `route_reactions.json`,
    the search statistics against the saved AiZynth trees, and the yield
    verdicts against Yield-BERT's own `applicable_as_yield_prediction` flag.
    """
    root = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "imatinib"))
    if not os.path.isdir(root):
        print("  imatinib/ not in this checkout; skipped")
        return
    sys.path.insert(0, os.path.join(_HERE, "real"))
    import measured_run as M  # type: ignore

    raw = json.loads(open(os.path.join(root, "route_reactions.json"),
                          encoding="utf-8").read())
    route = M.load_route(root)
    check(route["n_steps"] == len(raw),
          f"route has {route['n_steps']} steps, raw file has {len(raw)}")
    by_step = {r["forward_step"]: r for r in raw}
    for st in route["steps"]:
        src = by_step[st["index"]]
        check(st["reaction_smiles"] == src["forward_reaction_smiles"],
              f"step {st['index']} reaction SMILES does not match the raw file")
        check(st["aizynth_reaction_class"] == src["supported_reaction_class"],
              f"step {st['index']} lost AiZynthFinder's own class label")
        check(st["rxn_class"] != src["supported_reaction_class"]
              or src["supported_reaction_class"] not in ("0.0 Unrecognized",),
              f"step {st['index']} passes off an Unrecognized label as a class")

    summary = M.route_summary(root)
    check(not summary["run_log_disagrees_with_raw_file"],
          f"run record disagrees with the raw file: "
          f"{summary['run_log_disagrees_with_raw_file']}")

    bert = M.load_yield_bert(root)
    for rec in bert["results"]:
        est = M.bert_estimate(rec, bert)
        if rec["applicable_as_yield_prediction"]:
            continue
        check(est["value_percent"] is None,
              f"step {rec['forward_step']}: an out-of-domain raw output was "
              "passed through as a yield")
        check(est["raw_value_percent"] == rec["raw_diagnostic_percent_not_a_yield"],
              f"step {rec['forward_step']}: raw diagnostic value was altered")
    print(f"  {route['n_steps']} measured steps, "
          f"{sum(1 for r in bert['results'] if not r['applicable_as_yield_prediction'])} "
          "yield(s) correctly withheld")


if __name__ == "__main__":
    print(f"templates: {len(TEMPLATES)}")
    for fn in (
        test_parse,
        test_no_reactant_side_atom_lists,
        test_products_are_real_molecules,
        test_reference_routes,
        test_unsolvable_is_reported_not_faked,
        test_applicability_gate_binds_every_yield_model,
        test_measured_run_is_read_not_invented,
    ):
        print(f"- {fn.__name__}")
        fn()
    if FAILURES:
        print(f"\n{len(FAILURES)} FAILURE(S):")
        for f in FAILURES:
            print("  *", f)
        sys.exit(1)
    print("\nall checks passed")
