"""End-to-end pipeline: molecule in, evidence pack out.

    python3 -W ignore run_pipeline.py --smiles "<SMILES>" --name "<name>" --out runs/<name>

What it produces in the run directory:

    results.json        every number the report may quote, with its provenance
    evidence.md         the same content as readable Markdown -- this is the
                        file the report-writing model is given
    structures/*.png    target and starting-material depictions
    schemes/*.png       one scheme per step, plus a route overview
    run_log.txt         what ran, what was skipped and why

The pipeline never invents a result.  Any engine that is not installed is
recorded in `results.json` under `engines` with the reason it was skipped, and
the report is instructed to say so.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from typing import Any

_HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("retro", "conditions", "yields", "extras"):
    sys.path.insert(0, os.path.join(_HERE, sub))
sys.path.insert(0, _HERE)

import depict  # noqa: E402
import tree_figure  # noqa: E402
import planner  # noqa: E402
import rules as condition_rules  # noqa: E402
from predict import route_yield  # noqa: E402


def _engine_status() -> list[dict[str, Any]]:
    """Which prediction engines are actually available in this environment."""
    engines: list[dict[str, Any]] = []

    def probe(name: str, github: str, role: str, check) -> None:
        try:
            ok, detail = check()
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        engines.append({"name": name, "github": github, "role": role,
                        "available": ok, "detail": detail})

    def _aizynth():
        import importlib.util

        if importlib.util.find_spec("aizynthfinder") is None:
            return False, "package not installed (pip install aizynthfinder[all])"
        cfg = os.environ.get("AIZYNTH_CONFIG")
        if not cfg or not os.path.exists(cfg):
            return False, ("package installed but no model files: set AIZYNTH_CONFIG to a "
                           "config.yml produced by `download_public_data`")
        return True, f"config {cfg}"

    def _synthex():
        import importlib.util

        if importlib.util.find_spec("synthex") is None:
            return False, "package not installed (see references/models.md)"
        if not os.environ.get("GEMINI_API_KEY"):
            return False, "installed, but the agentic workflow needs GEMINI_API_KEY"
        return True, "installed"

    def _askcos():
        url = os.environ.get("ASKCOS_CONTEXT_URL")
        if not url:
            return False, "ASKCOS_CONTEXT_URL not set; start the context_recommender container"
        try:
            import urllib.request

            with urllib.request.urlopen(url.rstrip("/") + "/health", timeout=4) as resp:
                return resp.status == 200, f"{url} -> HTTP {resp.status}"
        except Exception as exc:  # noqa: BLE001
            return False, f"{url} unreachable: {exc}"

    def _parrot():
        path = os.environ.get("PARROT_DIR")
        if not path or not os.path.isdir(path):
            return False, "PARROT_DIR not set; clone wangxr0526/Parrot and download its checkpoints"
        return True, path

    def _rxn_yields():
        path = os.environ.get("RXN_YIELDS_CHECKPOINT")
        if not path or not os.path.exists(path):
            return False, "RXN_YIELDS_CHECKPOINT not set; no fine-tuned BERT checkpoint available"
        return True, path

    def _drfp():
        model_dir = os.environ.get(
            "DRFP_MODEL_DIR",
            os.path.normpath(os.path.join(_HERE, "..", "..", "..", "models")),
        )
        model = os.path.join(model_dir, "drfp_bh_xgb.ubj")
        if not os.path.exists(model):
            return False, (f"no trained model at {model}; run yields/train_drfp_model.py "
                           "or set DRFP_MODEL_DIR")
        if not os.path.exists(os.path.join(model_dir, "drfp_bh_domain.json")):
            return False, (f"model present but no applicability-domain vocabulary in {model_dir}; "
                           "run yields/build_domain.py")
        metrics_path = os.path.join(model_dir, "drfp_bh_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path, encoding="utf-8") as fh:
                m = json.load(fh)
            return True, (f"{m.get('dataset')} / {m.get('sheet')} held-out: "
                          f"R2={m.get('r2')} RMSE={m.get('rmse')}%")
        return True, model

    probe("AiZynthFinder", "https://github.com/MolecularAI/aizynthfinder",
          "retrosynthetic route prediction", _aizynth)
    probe("SynthEx", "https://github.com/schwallergroup/synthex/tree/submission",
          "agentic route planning for complex targets", _synthex)
    probe("ASKCOSv2 context_recommender",
          "https://gitlab.com/mlpds_mit/askcosv2/context_recommender",
          "reaction condition recommendation", _askcos)
    probe("Parrot", "https://github.com/wangxr0526/Parrot",
          "reaction condition (catalyst/solvent/reagent/temperature) prediction", _parrot)
    probe("rxn_yields", "https://github.com/rxn4chemistry/rxn_yields",
          "BERT reaction-yield regression", _rxn_yields)
    probe("DRFP", "https://github.com/reymond-group/drfp",
          "differential reaction fingerprint + gradient boosting yield model", _drfp)
    return engines


def _append_failures(path: str, results: dict[str, Any]) -> None:
    """Record every engine that did not run, in the project's failure log.

    A model that was not available is a result, not an absence of one: the
    report has to say which models were skipped and why, so the log is written
    on every run rather than only when something crashes.
    """
    unavailable = [e for e in results["engines"] if not e["available"]]
    no_route = not results["routes"]
    if not unavailable and not no_route:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new_file = not os.path.exists(path)
    with open(path, "a", encoding="utf-8") as fh:
        if new_file:
            fh.write("# 실패 및 미실행 기록\n\n")
            fh.write("파이프라인이 실행될 때마다 자동으로 추가된다. 사람이 지우지 않는다.\n")
        fh.write(f"\n## {results['name']} — {results['generated_at']}\n\n")
        fh.write(f"대상 SMILES: `{results['target'].get('smiles', '')}`\n\n")
        for e in unavailable:
            fh.write(f"### {e['name']} — 미실행\n\n")
            fh.write(f"- 역할: {e['role']}\n")
            fh.write(f"- 저장소: {e['github']}\n")
            fh.write(f"- 원문 사유: {e['detail']}\n")
            fh.write("- 영향: 이 모델의 결과가 보고서에 없다. "
                     "보고서에 '사용함'으로 적지 않는다.\n\n")
        if no_route:
            fh.write("### 경로 탐색 — 실패\n\n")
            fh.write(f"- 탐색 설정: 최대 깊이 {results['search']['max_depth']}, "
                     f"확장 {results['search']['expansions']}회, "
                     f"템플릿 {results['search']['n_templates']}종\n")
            fh.write("- 결과: 구입 가능한 출발물질까지 도달하는 경로를 찾지 못함\n")
            fh.write("- 영향: 이 물질에 대한 경로·조건·수율 절을 쓸 수 없다. "
                     "경로를 지어내지 않는다.\n\n")


def _route_conditions(route: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for step in route["steps"]:
        rec = condition_rules.recommend(step["rxn_class"], step["reactants"], step["product"])
        rec["step_index"] = step["index"]
        out.append(rec)
    return out


def _short_conditions(rec: dict[str, Any]) -> str:
    if not rec.get("conditions"):
        return "no curated conditions"
    c = rec["conditions"][0]
    bits = [b for b in (c["reagent"], c["catalyst"], c["base"], c["solvent"]) if b and b != "-"]
    return f"{', '.join(bits)}, {c['temperature_c']} C, {c['time_h']} h"


def run(smiles: str, name: str, outdir: str, max_depth: int, max_routes: int,
        max_expansions: int) -> dict[str, Any]:
    os.makedirs(outdir, exist_ok=True)
    log: list[str] = []

    def say(msg: str) -> None:
        print(msg)
        log.append(msg)

    t0 = time.time()
    say(f"target: {name}  {smiles}")

    engines = _engine_status()
    for e in engines:
        say(f"  engine {e['name']:32s} {'available' if e['available'] else 'SKIPPED'}: {e['detail']}")

    say("planning routes with the offline template planner")
    result = planner.plan(smiles, max_depth=max_depth, max_routes=max_routes,
                          max_expansions=max_expansions)
    say(f"  {len(result['routes'])} route(s), {result['search']['expansions']} expansions, "
        f"solved={result['search']['solved']}")

    target_props = depict.properties(smiles)

    routes_out: list[dict[str, Any]] = []
    for ri, route in enumerate(result["routes"]):
        rdir = os.path.join(outdir, f"route_{ri + 1}")
        conditions = _route_conditions(route)
        say(f"  route {ri + 1}: {route['n_steps']} steps, estimating yields")
        yields = route_yield(route["steps"])
        short_conditions = [_short_conditions(c) for c in conditions]
        step_yields = [
            ("예측하지 못함" if s["headline_percent"] is None else f"{s['headline_percent']}%")
            for s in yields["per_step"]
        ]
        figures = depict.draw_route(
            route, rdir, conditions=short_conditions, yields=step_yields,
        )
        tree_path = os.path.join(rdir, "schemes", "route_tree.png")
        tree_labels = [
            f"{st['template_name']} / {short_conditions[i]} / 예상수율 {step_yields[i]}"
            for i, st in enumerate(route["steps"])
        ]
        try:
            tree_figure.draw_tree(route, tree_path, tree_labels,
                                  title=f"{name} 역합성 트리 (경로 {ri + 1})")
            figures["tree"] = tree_path
        except Exception as exc:  # noqa: BLE001
            say(f"  route {ri + 1}: tree figure failed: {type(exc).__name__}: {exc}")
        routes_out.append({
            "rank": ri + 1,
            "n_steps": route["n_steps"],
            "search_score": route["score"],
            "mean_template_reliability": route["confidence"],
            "starting_materials": route["starting_materials"],
            "steps": route["steps"],
            "conditions": conditions,
            "yields": yields,
            "figures": figures,
        })

    results = {
        "name": name,
        "target": {"input_smiles": smiles, **target_props},
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "engines": engines,
        "search": result["search"],
        "routes": routes_out,
        "runtime_seconds": round(time.time() - t0, 1),
    }

    with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(outdir, "evidence.md"), "w", encoding="utf-8") as fh:
        fh.write(render_evidence(results, outdir))
    with open(os.path.join(outdir, "run_log.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    failures_path = os.environ.get(
        "FAILURES_MD",
        os.path.normpath(os.path.join(_HERE, "..", "..", "..", "docs", "failures.md")),
    )
    try:
        _append_failures(failures_path, results)
        say(f"recorded unavailable engines in {failures_path}")
    except Exception as exc:  # noqa: BLE001
        say(f"could not write {failures_path}: {type(exc).__name__}: {exc}")
    say(f"wrote results.json, evidence.md and figures to {outdir} "
        f"({results['runtime_seconds']} s)")
    return results


def render_evidence(results: dict[str, Any], outdir: str) -> str:
    """Markdown evidence pack -- the only file the report writer needs to read."""
    t = results["target"]
    lines: list[str] = []
    a = lines.append

    a(f"# Evidence pack: {results['name']}")
    a("")
    a(f"Generated {results['generated_at']} by the `synthesis-route-report` skill.")
    a("Every number below carries its source. Numbers labelled `reaction-class prior` or")
    a("`knowledge-base` are literature-typical values, not model output.")
    a("")

    a("## 1. Target")
    a("")
    a(f"- Name: {results['name']}")
    a(f"- SMILES: `{t.get('smiles', t['input_smiles'])}`")
    a(f"- Formula: {t.get('formula')}  |  MW {t.get('mw')}  |  exact mass {t.get('exact_mass')}")
    a(f"- cLogP {t.get('clogp')}  |  TPSA {t.get('tpsa')} A^2  |  HBD {t.get('hbd')}  |  HBA {t.get('hba')}")
    a(f"- Rings {t.get('rings')} ({t.get('aromatic_rings')} aromatic)  |  rotatable bonds "
      f"{t.get('rotatable_bonds')}  |  stereocentres {t.get('stereocentres')}")
    a(f"- InChIKey: `{t.get('inchikey')}`")
    a("")

    a("## 2. Prediction engines used in this run")
    a("")
    a("| Model | Role | Status in this run | GitHub |")
    a("|---|---|---|---|")
    for e in results["engines"]:
        status = "used" if e["available"] else f"not used - {e['detail']}"
        a(f"| {e['name']} | {e['role']} | {status} | {e['github']} |")
    a("")
    a(f"Route search engine: `{results['search']['engine']}` "
      f"({results['search']['n_templates']} curated retro templates, "
      f"stock model `{results['search']['stock_model']}`, "
      f"max depth {results['search']['max_depth']}, "
      f"{results['search']['expansions']} expansions).")
    a("")

    if not results["routes"]:
        a("## 3. Result: no route found")
        a("")
        a("The planner did not reach commercially available starting materials within the")
        a("search budget. This is a genuine negative result and must be reported as one:")
        a("do not invent a route. State the search settings above, and discuss why the")
        a("target is hard (ring system, stereocentre count, absence of a matching template).")
        return "\n".join(lines) + "\n"

    a("## 3. Routes")
    a("")
    for route in results["routes"]:
        a(f"### Route {route['rank']} - {route['n_steps']} steps "
          f"(overall predicted yield {route['yields']['overall_percent']} %)")
        a("")
        a(f"- Mean template reliability: {route['mean_template_reliability']}")
        a(f"- Starting materials: " + ", ".join(f"`{s}`" for s in route["starting_materials"]))
        if route["figures"].get("tree"):
            a(f"- Tree figure (target on top, precursors below): "
              f"`{os.path.relpath(route['figures']['tree'], outdir)}`")
        if route["figures"].get("overview"):
            a(f"- Route overview figure: `{os.path.relpath(route['figures']['overview'], outdir)}`")
        if route["figures"]["structures"].get("starting_materials"):
            a(f"- Starting-material figure: "
              f"`{os.path.relpath(route['figures']['structures']['starting_materials'], outdir)}`")
        a("")
        for i, step in enumerate(route["steps"]):
            cond = route["conditions"][i]
            yld = route["yields"]["per_step"][i]
            a(f"#### Step {step['index']}: {step['template_name']}")
            a("")
            a(f"- Reaction SMILES: `{step['reaction_smiles']}`")
            a(f"- Figure: `{os.path.relpath(route['figures']['steps'][i]['path'], outdir)}`")
            a(f"- Reaction class: `{step['rxn_class']}`; template reliability "
              f"{step['template_reliability']}")
            a(f"- Chemistry note: {step['note']}")
            a(f"- Literature anchor: {step['refs']}")
            a("")
            a("Recommended conditions (source: " + cond["source"] + "):")
            a("")
            a("| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |")
            a("|---|---|---|---|---|---|---|---|")
            for j, c in enumerate(cond["conditions"], 1):
                a(f"| {j} | {c['reagent']} | {c['catalyst']} | {c['base']} | {c['solvent']} "
                  f"| {c['temperature_c']} | {c['time_h']} | {c['atmosphere']} |")
            a("")
            for c in cond["conditions"]:
                if c.get("rationale"):
                    a(f"- Why: {c['rationale']}")
            for n in cond["notes"]:
                a(f"- Note: {n}")
            for al in cond["alerts"]:
                a(f"- Substrate alert: {al}")
            a("")
            a(f"Predicted yield: **{yld['headline_percent']} %** "
              f"(source: {yld['headline_source']})")
            a("")
            for est in yld["estimates"]:
                val = est.get("value_percent")
                a(f"- {est['source']}: "
                  + (f"{val} %" if val is not None else "not quoted")
                  + f" - {est['comment']}")
                if est.get("penalties"):
                    for p in est["penalties"]:
                        a(f"    - {p}")
            a("")
        a(f"Overall yield for route {route['rank']}: "
          f"**{route['yields']['overall_percent']} %**. {route['yields']['comment']}")
        a("")

    a("## 4. What this run cannot tell you")
    a("")
    a("- The route search is template-based. It can only propose disconnections that are in")
    a("  the curated library, so an unusual ring construction will simply not appear.")
    a("- Stock availability comes from the "
      f"`{results['search']['stock_model']}` model. The surrogate heuristic calls a fragment")
    a("  buyable when it is small and simple, which is optimistic: check the starting")
    a("  materials against a real supplier catalogue before quoting a price or a lead time.")
    a("- Yields labelled `reaction-class prior` are literature expectations for the class,")
    a("  not predictions from this substrate. Only values labelled `drfp-xgboost` or")
    a("  `rxn_yields` come from a trained model, and the DRFP model is quoted only inside")
    a("  its applicability domain.")
    a("- No model here checks regiochemistry, stereochemistry or protecting-group strategy.")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--smiles", required=True)
    ap.add_argument("--name", default="target")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-depth", type=int, default=6)
    ap.add_argument("--max-routes", type=int, default=3)
    ap.add_argument("--max-expansions", type=int, default=20000)
    args = ap.parse_args()
    run(args.smiles, args.name, args.out, args.max_depth, args.max_routes,
        args.max_expansions)


if __name__ == "__main__":
    main()
