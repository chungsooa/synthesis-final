"""Load a *measured* run: the raw outputs of the real tools, as produced on the
user's own machine, and turn them into the same record shape the offline
pipeline produces.

Why this exists
---------------
The offline template planner in `retro/` is a fallback: it runs anywhere, with
no model weights.  When the real tools have actually been run -- AiZynthFinder
for the route, ASKCOS context_recommender and Parrot for the conditions,
Yield-BERT for the yield -- their output is the primary result and the offline
planner's route is demoted to a cross-check.

This module reads only what the tools wrote.  It adds no number of its own.
The one judgement it contributes is the reaction-class label for each step
(AiZynthFinder returned `0.0 Unrecognized` for both), and every record that
carries such a label says so in `class_label_source`.

Expected directory layout (as committed in `imatinib/`):

    route_reactions.json            steps extracted from the AiZynth tree
    raw/aizynth_imatinib.json.gz    the AiZynth output itself
    raw/askcos_raw.json             POST /api/v2/condition/FP responses
    raw/parrot_raw.csv              Parrot inference.py output
    raw/yieldbert_route_results.json Yield-BERT run with the applicability gate
"""

from __future__ import annotations

import csv
import gzip
import json
import os
from typing import Any

# SMILES -> Korean name, for the condition tables.  Only solvents and reagents
# that actually appear in the committed raw output are listed; anything else is
# printed as its SMILES rather than guessed at.
NAMES: dict[str, str] = {
    "CO": "메탄올",
    "C1CCOC1": "THF",
    "CC(C)O": "2-프로판올",
    "CCCCO": "1-뷰탄올",
    "Cc1ccccc1": "톨루엔",
    "CN(C)C=O": "DMF",
    "C1COCCO1": "1,4-다이옥세인",
    "O": "물",
    "Cl": "염산",
    "C[Al](C)C": "트라이메틸알루미늄",
    "CCN(C(C)C)C(C)C": "DIPEA",
    "C[O-].[Na+]": "소듐 메톡사이드",
    "[H-].[Na+]": "수소화 소듐",
    "O=C([O-])[O-].[K+].[K+]": "탄산 포타슘",
    "Cc1ccc(S(=O)(=O)O)cc1": "p-톨루엔설폰산",
    "CN(C)c1ccncc1": "DMAP",
    "C[Si](C)(C)[N-][Si](C)(C)C.[Na+]": "NaHMDS",
    "CC(C)[Mg]Cl": "아이소프로필마그네슘 클로라이드",
    "[Na]": "나트륨",
}

# Reaction-class labels this module assigns, with the reason.  AiZynthFinder's
# own classifier returned "0.0 Unrecognized" for both steps, so the class has to
# come from reading the transformation.
CLASS_BY_STEP: dict[int, dict[str, str]] = {
    1: {
        "rxn_class": "aminolysis",
        "template_name": "에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)",
        "why": "메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.",
    },
    2: {
        "rxn_class": "snar",
        "template_name": "방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)",
        "why": ("2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 "
                "팔라듐 없이도 아릴아민이 치환한다."),
    },
}


def name(smiles: str) -> str:
    return NAMES.get(smiles, smiles)


def _read_json(path: str) -> Any:
    with open(path, "rb") as fb:
        head = fb.read(2)
    opener = gzip.open if head == b"\x1f\x8b" else open
    with opener(path, "rt", encoding="utf-8") as fh:  # type: ignore[call-overload]
        return json.load(fh)


# --------------------------------------------------------------------------
# route


def load_route(root: str) -> dict[str, Any]:
    """The AiZynthFinder top route, in the shape `run_pipeline` expects."""
    steps_raw = _read_json(os.path.join(root, "route_reactions.json"))
    steps_raw.sort(key=lambda s: s["forward_step"])

    steps: list[dict[str, Any]] = []
    for s in steps_raw:
        meta = CLASS_BY_STEP[s["forward_step"]]
        reactants, product = s["forward_reaction_smiles"].split(">>")
        steps.append({
            "index": s["forward_step"],
            "reaction_smiles": s["forward_reaction_smiles"],
            "product": product,
            "reactants": reactants.split("."),
            "template_name": meta["template_name"],
            "rxn_class": meta["rxn_class"],
            "class_label_source": (
                "이 스킬이 변환을 읽고 붙인 분류. AiZynthFinder 자체 분류기는 "
                f"'{s['supported_reaction_class']}'를 돌려주었다."
            ),
            "template_reliability": None,
            "policy_probability": s["policy_probability"],
            "aizynth_reaction_class": s["supported_reaction_class"],
            "reactants_in_stock": s["reactants_in_stock"],
            "note": meta["why"],
            "refs": "Deadman et al., Org. Biomol. Chem. 2013, 11, 1766",
        })

    starting_materials = sorted(
        {smi for s in steps_raw for smi, ok in s["reactants_in_stock"].items() if ok}
    )
    return {
        "target": steps[-1]["product"],
        "n_steps": len(steps),
        "starting_materials": starting_materials,
        "steps": steps,
        "score": None,
        "confidence": None,
    }


def route_summary(root: str) -> dict[str, Any]:
    """Search statistics for the AiZynthFinder run.

    `raw/aizynth_imatinib.json.gz` holds only the saved route trees, so the
    totals for the whole search come from the run record the user wrote down
    while running it.  The two are kept apart on purpose: everything under
    `verifiable_in_raw_file` is recomputed here from the file itself, and
    anything else is labelled as coming from the run log.
    """
    trees = _read_json(os.path.join(root, "raw", "aizynth_imatinib.json.gz"))
    if isinstance(trees, dict):
        trees = trees.get("trees", [trees])
    top = trees[0]
    scores = top.get("scores", {})
    record = _read_json(os.path.join(root, "aizynth_run_record.json"))

    measured = {
        "trees_saved": len(trees),
        "all_trees_solved": all(t.get("metadata", {}).get("is_solved")
                                for t in trees),
        "top_state_score": scores.get("state score"),
        "top_route_n_reactions": scores.get("number of reactions"),
        "top_route_n_precursors": scores.get("number of pre-cursors"),
        "top_route_n_precursors_in_stock": scores.get(
            "number of pre-cursors in stock"),
        "top_route_created_at_iteration": top.get("metadata", {}).get(
            "created_at_iteration"),
    }
    mismatch = {k: (v, record["verifiable_in_raw_file"].get(k))
                for k, v in measured.items()
                if k in record["verifiable_in_raw_file"]
                and record["verifiable_in_raw_file"][k] != v}
    return {
        "engine": "aizynthfinder",
        "version": record["version"],
        "command": record["command"],
        "environment": record["environment"],
        "stock": record["stock"],
        "from_raw_file": measured,
        "from_run_log": record["reported_by_run_log"],
        "run_log_disagrees_with_raw_file": mismatch,
    }


# --------------------------------------------------------------------------
# conditions


def _askcos_rows(entry: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for rank, rec in enumerate(entry["response"][:3], 1):
        solvents = [a["smi_or_name"] for a in rec["agents"] if not a.get("role")]
        rows.append({
            "rank": rank,
            "reagent": "-",
            "catalyst": "-",
            "base": "-",
            "solvent": " + ".join(name(s) for s in solvents) or "-",
            # ASKCOS reports kelvin.  The converted value is what the report
            # reads, and the raw number is carried alongside so the table can
            # show it and a reader can check the conversion against raw/.
            "temperature_c": round(rec["temperature"] - 273.15, 1),
            "temperature_k_raw": round(rec["temperature"], 2),
            "time_h": "미확인",
            "atmosphere": "미확인",
            "score": round(rec["score"], 4),
        })
    return rows


# Parrot reports catalyst / solvent / reagent columns and no base column, so a
# reagent that is in fact the base lands in `reagent1`.  The table keeps the
# tool's own column, rather than re-assigning roles.
_BASIC = {"CCN(C(C)C)C(C)C", "C[O-].[Na+]", "[H-].[Na+]", "O=C([O-])[O-].[K+].[K+]"}


def _parrot_rows(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    out = []
    for rank, r in enumerate(rows[:3], 1):
        reagents = [r.get(k, "") for k in ("reagent1", "reagent2")]
        reagents = [x for x in reagents if x]
        solvents = [r.get(k, "") for k in ("solvent1", "solvent2")]
        solvents = [x for x in solvents if x]
        base = [x for x in reagents if x in _BASIC]
        other = [x for x in reagents if x not in _BASIC]
        out.append({
            "rank": rank,
            "reagent": " + ".join(name(x) for x in other) or "-",
            "catalyst": name(r["catalyst1"]) if r.get("catalyst1") else "-",
            "base": " + ".join(name(x) for x in base) or "-",
            "solvent": " + ".join(name(x) for x in solvents) or "-",
            "temperature_c": "미출력",
            "time_h": "미출력",
            "atmosphere": "미확인",
            "score": float(r["scores"]),
        })
    return out


def load_conditions(root: str) -> list[dict[str, Any]]:
    askcos = _read_json(os.path.join(root, "raw", "askcos_raw.json"))
    by_step = {e["forward_step"]: e for e in askcos}

    with open(os.path.join(root, "raw", "parrot_raw.csv"), newline="",
              encoding="utf-8") as fh:
        parrot_rows = list(csv.DictReader(fh))
    # Parrot writes the reaction SMILES only on the top-1 row of each block.
    blocks: list[list[dict[str, str]]] = []
    for row in parrot_rows:
        if row["rxn_smiles"]:
            blocks.append([])
        if blocks:
            blocks[-1].append(row)

    out = []
    for i, step in enumerate(sorted(by_step)):
        out.append({
            "step_index": step,
            "source": ("ASKCOS context_recommender v2 + Parrot (USPTO 모형) — "
                       "집 노트북 WSL 실측 출력"),
            "askcos": {
                "endpoint": "POST /api/v2/condition/FP",
                "note": ("온도는 K로 나와 °C로 바꾼 값이다. 성분 양(amt)은 단위 없는 "
                         "상대값이라 옮기지 않았다. 시간·분위기는 이 모형이 내지 않는다."),
                "rows": _askcos_rows(by_step[step]),
            },
            "parrot": {
                "command": ("python inference.py --config_path "
                            "configs/config_inference_use_uspto.yaml --gpu -1"),
                "note": ("이 모형은 온도를 내지 않는다. 염기 전용 열이 없어 염기 역할 "
                         "시약도 reagent 열에 들어온다."),
                "rows": _parrot_rows(blocks[i]) if i < len(blocks) else [],
            },
            "notes": [],
            "alerts": [],
        })
    return out


# --------------------------------------------------------------------------
# yields


def load_tool_status(root: str) -> list[dict[str, Any]]:
    """Each tool's state **on the machine the tools actually ran on**.

    The pipeline's own probe can only see this container, where a tool may be
    absent for reasons that have nothing to do with the run being reported.
    Reporting "package not installed" next to a section that describes an
    offline demo passing on the user's laptop is a contradiction, so when this
    file is present its wording wins for the tools it covers.
    """
    path = os.path.join(root, "tool_status.json")
    if not os.path.exists(path):
        return []
    return _read_json(path).get("tools", [])


def load_yield_bert(root: str) -> dict[str, Any]:
    return _read_json(os.path.join(root, "raw", "yieldbert_route_results.json"))


def bert_estimate(record: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any]:
    """One measured Yield-BERT result, as a `predict.py`-shaped estimate."""
    applicable = record["applicable_as_yield_prediction"]
    raw = record.get("raw_diagnostic_percent_not_a_yield")
    return {
        "source": "rxn_yields (Yield-BERT) — 집 노트북 실측",
        "checkpoint": meta["checkpoint"],
        "value_percent": record.get("predicted_percent") if applicable else None,
        "raw_value_percent": raw,
        # The report prints one decimal place.  Recording the rounded value too
        # means every number the report shows can be found in results.json.
        "raw_value_percent_rounded": round(raw, 1) if raw is not None else None,
        "not_predicted": not applicable,
        "comment": (
            "적용범위 밖이라 수율로 읽지 않는다. 괄호 안 값은 모형이 내놓은 원시 "
            "출력일 뿐 수율이 아니다."
            if not applicable else "적용범위 안에서 나온 예측이다."
        ),
        "penalties": record["reasons"],
    }
