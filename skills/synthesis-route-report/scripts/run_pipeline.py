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
for sub in ("retro", "conditions", "yields", "extras", "real"):
    sys.path.insert(0, os.path.join(_HERE, sub))
sys.path.insert(0, _HERE)

import depict  # noqa: E402
import tree_figure  # noqa: E402
import planner  # noqa: E402
import rules as condition_rules  # noqa: E402
from predict import route_yield  # noqa: E402
import measured_run  # noqa: E402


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


def condition_blocks(cond: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Condition tables for one step, one per tool.

    A measured record holds one block per tool that really ran, so the report
    can put them side by side instead of merging them into a single ranking --
    the tools disagree, and the disagreement is a result in itself.  A record
    from the built-in knowledge base holds a single ranking under `conditions`.
    """
    blocks: list[tuple[str, dict[str, Any]]] = []
    if "askcos" in cond:
        blocks.append(("ASKCOS context_recommender", cond["askcos"]))
    if "parrot" in cond:
        blocks.append(("Parrot", cond["parrot"]))
    if not blocks:
        blocks.append(("내장 지식베이스", {"rows": cond.get("conditions", []),
                                     "note": None}))
    return blocks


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
    return f"{', '.join(bits)}, {c['temperature_c']} °C, {c['time_h']} h"


def _step_yield_label(estimate: dict[str, Any]) -> str:
    """What the figures may print for one step's yield.

    Only a value a model actually produced is printed as a number.  A
    reaction-class prior is a literature expectation for the transformation,
    not a prediction for this substrate, so a figure that puts it beside an
    arrow would be read as a predicted yield.  It stays in the report's own
    table, labelled, and out of every figure.
    """
    if (estimate["headline_percent"] is not None
            and estimate["headline_source"] != "reaction-class prior"):
        return f"{estimate['headline_percent']}%"
    return "예측하지 못함"


def _measured_route(root: str, outdir: str, name: str,
                    say) -> dict[str, Any]:
    """Build the rank-1 route record from the real tools' own output."""
    route = measured_run.load_route(root)
    summary = measured_run.route_summary(root)
    conditions = measured_run.load_conditions(root)
    say(f"  measured route: {route['n_steps']} steps from {summary['engine']} "
        f"{summary['version']}")

    yields = route_yield(route["steps"])
    bert = measured_run.load_yield_bert(root)
    by_step = {r["forward_step"]: r for r in bert["results"]}
    for i, step in enumerate(route["steps"]):
        rec = by_step.get(step["index"])
        if rec is None:
            continue
        est = measured_run.bert_estimate(rec, bert)
        per_step = yields["per_step"][i]
        # The measured result replaces any locally recomputed Yield-BERT
        # estimate: it is the same checkpoint, run by the user on their own
        # machine, and that run is the evidence the report cites.
        per_step["estimates"] = [
            e for e in per_step["estimates"] if not e["source"].startswith("rxn_yields")
        ]
        per_step["estimates"].insert(0, est)
        if est["value_percent"] is not None:
            per_step["headline_percent"] = est["value_percent"]
            per_step["headline_source"] = est["source"]
    # Swapping in the measured estimates can change which steps have a model
    # value, so the overall figure is recomputed by the same rule rather than
    # patched: it exists only when every step has one.
    modelled = [e for e in yields["per_step"]
                if e["headline_percent"] is not None
                and e["headline_source"] != "reaction-class prior"]
    if len(modelled) == len(yields["per_step"]) and yields["per_step"]:
        product = 1.0
        for est in yields["per_step"]:
            product *= est["headline_percent"] / 100.0
        yields["overall_percent"] = round(product * 100.0, 1)
        yields["overall_not_computed_reason"] = None
    else:
        n = len(yields["per_step"]) - len(modelled)
        yields["overall_percent"] = None
        yields["overall_not_computed_reason"] = (
            f"{len(yields['per_step'])}단계 중 {n}단계가 적용범위 밖이라 모델 수율이 "
            "없다. 반응군 전형값을 곱해 전체 수율을 만들지 않는다.")
        yields["comment"] = yields["overall_not_computed_reason"]

    rdir = os.path.join(outdir, "route_measured")
    short = [
        (c["askcos"]["rows"][0]["solvent"] + f", {c['askcos']['rows'][0]['temperature_c']} °C"
         if c["askcos"]["rows"] else "조건 미출력")
        for c in conditions
    ]
    step_yields = [_step_yield_label(s) for s in yields["per_step"]]
    figures = depict.draw_route(route, rdir, conditions=short, yields=step_yields)
    tree_path = os.path.join(rdir, "schemes", "route_tree.png")
    labels = [
        f"{st['template_name']} / {short[i]} / 수율 {step_yields[i]}"
        for i, st in enumerate(route["steps"])
    ]
    try:
        tree_figure.draw_tree(route, tree_path, labels,
                              title=f"{name} 역합성 트리 (AiZynthFinder 실측 경로)")
        figures["tree"] = tree_path
    except Exception as exc:  # noqa: BLE001
        say(f"  measured route: tree figure failed: {type(exc).__name__}: {exc}")

    return {
        "rank": 1,
        "measured": True,
        "provenance": summary,
        "n_steps": route["n_steps"],
        "search_score": summary["from_raw_file"]["top_state_score"],
        "mean_template_reliability": None,
        "starting_materials": route["starting_materials"],
        "steps": route["steps"],
        "conditions": conditions,
        "yields": yields,
        "figures": figures,
    }


def _measured_engines(summary: dict[str, Any], root: str) -> list[dict[str, Any]]:
    """Engine rows for the tools that really ran, on the user's own machine."""
    return [
        {"name": "AiZynthFinder", "role": "합성 경로",
         "github": "https://github.com/MolecularAI/aizynthfinder",
         "available": True,
         "detail": (f"{summary['version']} — {summary['environment']}; "
                    f"경로 {summary['from_run_log']['n_routes']}종 중 "
                    f"{summary['from_run_log']['n_solved_routes']}종 해결, "
                    f"상위 경로 state score {summary['from_raw_file']['top_state_score']:.3f}")},
        {"name": "ASKCOS context_recommender", "role": "반응 조건",
         "github": "https://gitlab.com/mlpds_mit/askcosv2/context_recommender",
         "available": True,
         "detail": "POST /api/v2/condition/FP, 단계별 상위 3건 저장 (온도 K → °C 변환)"},
        {"name": "Parrot", "role": "반응 조건",
         "github": "https://github.com/wangxr0526/Parrot",
         "available": True,
         "detail": "config_inference_use_uspto.yaml, CPU 추론, 단계별 top-15 저장 (온도 미출력)"},
        {"name": "rxn_yields (Yield-BERT)", "role": "산출율",
         "github": "https://github.com/rxn4chemistry/rxn_yields",
         "available": True,
         "detail": "buchwald_hartwig/FullCV_01_split_2768 체크포인트, 두 단계 모두 적용범위 밖 판정"},
    ] + [
        # A tool that was installed and exercised on the user's machine but
        # never run on the target: `available` stays False, and the detail is
        # the laptop's own wording rather than this container's probe.
        {"name": t["name"], "role": t["role"], "github": t["github"],
         "available": bool(t.get("ran_on_target")),
         "detail": t["status_ko"]}
        for t in measured_run.load_tool_status(root)
    ]


def run(smiles: str, name: str, outdir: str, max_depth: int, max_routes: int,
        max_expansions: int, measured_dir: str | None = None) -> dict[str, Any]:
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
    measured_summary: dict[str, Any] | None = None
    if measured_dir:
        say(f"loading measured tool output from {measured_dir}")
        measured = _measured_route(measured_dir, outdir, name, say)
        measured_summary = measured["provenance"]
        routes_out.append(measured)
        measured_engines = _measured_engines(measured_summary, measured_dir)
        # A measured row supersedes the probe row for the same tool.  The two
        # name the tool slightly differently ("ASKCOSv2 context_recommender"
        # against "ASKCOS context_recommender"), so the match is on the role
        # plus a keyword, not on the full name.
        superseded = {"aizynthfinder", "askcos", "parrot", "rxn_yields", "synthex"}

        def key(row: dict[str, Any]) -> str | None:
            low = row["name"].lower()
            return next((k for k in superseded if k in low.replace(" ", "")), None)

        taken = {key(m) for m in measured_engines}
        engines = measured_engines + [e for e in engines if key(e) not in taken]
        for e in engines:
            say(f"  engine {e['name']:32s} "
                f"{'available' if e['available'] else 'SKIPPED'}: {e['detail']}")

    offset = len(routes_out)
    for ri, route in enumerate(result["routes"]):
        rdir = os.path.join(outdir, f"route_{ri + 1 + offset}")
        conditions = _route_conditions(route)
        say(f"  route {ri + 1 + offset}: {route['n_steps']} steps, estimating yields")
        yields = route_yield(route["steps"])
        short_conditions = [_short_conditions(c) for c in conditions]
        step_yields = [_step_yield_label(s) for s in yields["per_step"]]
        figures = depict.draw_route(
            route, rdir, conditions=short_conditions, yields=step_yields,
        )
        tree_path = os.path.join(rdir, "schemes", "route_tree.png")
        tree_labels = [
            f"{st['template_name']} / {short_conditions[i]} / 수율 {step_yields[i]}"
            for i, st in enumerate(route["steps"])
        ]
        try:
            tree_figure.draw_tree(route, tree_path, tree_labels,
                                  # rank, not loop index: with the measured
                                  # route taking rank 1, the control routes
                                  # start at 2 and the title said 1.
                                  title=f"{name} 역합성 트리 (경로 {ri + 1 + offset})")
            figures["tree"] = tree_path
        except Exception as exc:  # noqa: BLE001
            say(f"  route {ri + 1 + offset}: tree figure failed: {type(exc).__name__}: {exc}")
        routes_out.append({
            "rank": ri + 1 + offset,
            "measured": False,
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
        "measured_search": measured_summary,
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
          f"(overall predicted yield "
          f"{route['yields']['overall_percent'] or 'not computed'})")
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
            for tool, block in condition_blocks(cond):
                a(f"*{tool}*")
                a("")
                a("| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |")
                a("|---|---|---|---|---|---|---|---|")
                for j, c in enumerate(block["rows"], 1):
                    a(f"| {j} | {c['reagent']} | {c['catalyst']} | {c['base']} | {c['solvent']} "
                      f"| {c['temperature_c']} | {c['time_h']} | {c['atmosphere']} |")
                a("")
                if block.get("note"):
                    a(f"- {block['note']}")
                a("")
            for c in cond.get("conditions", []):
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
        overall = route["yields"]["overall_percent"]
        a(f"Overall yield for route {route['rank']}: "
          + (f"**{overall} %**. " if overall is not None else "**not computed**. ")
          + route["yields"]["comment"])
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
    ap.add_argument("--measured", default=None,
                    help="directory holding the real tools' own output "
                         "(route_reactions.json + raw/), e.g. the repo's imatinib/. "
                         "Given, that route becomes route 1 and the offline "
                         "planner's routes become the cross-check.")
    args = ap.parse_args()
    run(args.smiles, args.name, args.out, args.max_depth, args.max_routes,
        args.max_expansions, measured_dir=args.measured)


if __name__ == "__main__":
    main()
