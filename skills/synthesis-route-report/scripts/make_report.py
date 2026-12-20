"""Render the report scaffold from a run's results.json.

Division of labour, and the reason for it:

* **This script** writes everything that must be identical every time the skill
  is run -- the tables, the figure references, the provenance labels, the
  applicability verdicts. Those are facts from `results.json`, and a language
  model rewriting them by hand is exactly how a number loses its source.
* **The report-writing model** (Solar Pro 4) writes the prose into the marked
  slots, following `references/writing_style.md`.

So the figures and numbers are reproducible, and the writing -- which is what
the style rubric grades -- is the model's. When the prose reads badly the fix
is `writing_style.md`, not the generated file.

    python3 -W ignore make_report.py --results runs/<name>/results.json \\
        --out report/<name>-보고서.md
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
from typing import Any

# A slot is ONE visible line, not an HTML comment plus a placeholder.  A
# comment is invisible in the rendered docx, so a writing model that appends
# its prose instead of replacing the marker leaves the instruction in the
# finished report and nobody sees it until the PDF is read.  One visible line
# cannot be missed, and "replace this line" is an instruction a model follows
# more reliably than "delete the comment above".
SLOT = "> **[WRITE {n}]** {hint}  ← 이 줄 전체를 본문 문장으로 바꾼다. 줄을 남기지 않는다."


def _subject(word: str) -> str:
    """Attach the right Korean subject particle to a name.

    Printing "SynthEx은(는)" in a submitted report looks like a template that
    was never finished, so the particle is chosen from the last character:
    a final consonant takes 은, otherwise 는.  A name ending in a Latin letter
    is judged by how that letter is read in Korean.
    """
    last = word.strip()[-1:]
    if not last:
        return word
    code = ord(last)
    if 0xAC00 <= code <= 0xD7A3:
        has_final = (code - 0xAC00) % 28 != 0
    elif last.isalpha() and last.isascii():
        # Only these letters are read with a final consonant in Korean:
        # l 엘, m 엠, n 엔, r 알.  The rest end in a vowel when spelled out
        # (x 엑스, s 에스, t 티, p 피, f 에프, k 케이 …).
        has_final = last.lower() in "lmnr"
    elif last.isdigit():
        has_final = last in "0136780"
    else:
        return f"{word}은(는)"
    return word + ("은" if has_final else "는")


def _condition_blocks(cond: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Condition tables for one step, one per tool that produced them.

    The brief is explicit that ASKCOS and Parrot results go side by side and are
    never merged into one ranking: where they disagree, the disagreement is
    itself a result.
    """
    blocks: list[tuple[str, dict[str, Any]]] = []
    if "askcos" in cond:
        blocks.append(("ASKCOS context_recommender", cond["askcos"]))
    if "parrot" in cond:
        blocks.append(("Parrot", cond["parrot"]))
    if not blocks:
        blocks.append(("내장 지식베이스",
                       {"rows": cond.get("conditions", []), "note": None}))
    return blocks


def _literature_yield_table(route: dict[str, Any]) -> list[str]:
    """Reported literature yields for the reaction classes this route uses.

    This is a separate table from anything a model produced.  It is the only
    place a yield number for imatinib appears in the report, every row carries
    the paper it came from, and the `비교 가능한가` column says where the
    literature reaction differs from this route's.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "references", "literature_yields.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        lit = json.load(fh)
    citations = lit.get("_citations_short") or lit.get("_citations", {})
    classes = {st["rxn_class"] for st in route["steps"]}
    entries = [e for e in lit.get("steps", [])
               if e.get("rxn_class") in classes and e.get("yield_percent") is not None]
    if not entries:
        return []
    rows = ["**문헌이 보고한 수율 — 이 보고서가 낸 값이 아니다**", "",
            "| 문헌 반응 | 문헌 수율 | 이 경로와 같은가 | 출처 |",
            "|---|---|---|---|"]
    for e in entries:
        short = citations.get(e.get("source_key", ""), e.get("source_key", "—"))
        rows.append(f"| {e['description']} | {e['yield_percent']} % "
                    f"| {e.get('note', '—')} | {short} |")
    rows.append("")
    rows.append("전체 인용은 부록 B에 있다.")
    return rows


def _repo_root() -> str:
    return os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "..", "..", ".."))


def _accessibility_value_hint(run_dir: str) -> str:
    """The two values of section 8.3, with the particle already attached.

    `(으)로` after a number depends on the last digit, and a writing model gets
    it wrong often enough that `check_numbers.py` now checks it ("0.971으로"
    came back twice).  Handing over the finished phrase removes the choice.
    """
    path = os.path.join(run_dir, "geometry", "accessibility.json")
    if not os.path.exists(path):
        return ""
    try:
        with open(path, encoding="utf-8") as fh:
            rows = json.load(fh).get("rows", [])
    except (OSError, json.JSONDecodeError):
        return ""
    # 끝자리가 0·3·6이면 '으로', 아니면 '로'.
    phrases = []
    for r in rows:
        if r.get("route") != 1 or r.get("relative_accessibility") is None:
            continue
        value = f"{r['relative_accessibility']}"
        particle = "으로" if value[-1] in "036" else "로"
        phrases.append(f"「{value}{particle}」")
    if not phrases:
        return ""
    return ("값에 조사를 붙여 쓸 때는 " + ", ".join(phrases)
            + " 형태를 그대로 쓴다. ")


def _dsv_hint(run_dir: str) -> str:
    """What to say about the 3D-viewer captures, when there are any."""
    if not _dsv_figures(run_dir):
        return ""
    return ("3D 뷰어 화면이 함께 실려 있으므로, 표의 상대 노출도와 그 화면에서 "
            "보이는 것이 어떻게 맞물리는지 한 문장을 더할 것. 화면의 구조는 표의 "
            "SASA를 잰 입체배좌와 같은 파일이다.")


def _trim_border(src: str, dest_dir: str) -> str:
    """Crop the viewer's empty background off a screen capture.

    A 3D viewer saves the whole canvas, so a capture arrives with a wide band
    of background above and below the molecule.  On the page that band is
    blank paper against a 20-page limit.  The crop is the image's own uniform
    border and nothing else; if there is none, or PIL is missing, the original
    is used unchanged.
    """
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return src
    try:
        img = Image.open(src).convert("RGB")
        bg = Image.new("RGB", img.size, img.getpixel((0, 0)))
        box = ImageChops.difference(img, bg).getbbox()
        if not box:
            return src
        pad = 12
        box = (max(0, box[0] - pad), max(0, box[1] - pad),
               min(img.width, box[2] + pad), min(img.height, box[3] + pad))
        if (box[2] - box[0]) * (box[3] - box[1]) >= 0.97 * img.width * img.height:
            return src
        os.makedirs(dest_dir, exist_ok=True)
        out = os.path.join(dest_dir, "trimmed_" + os.path.basename(src))
        img.crop(box).save(out)
        return out
    except Exception:  # noqa: BLE001
        return src


def _dsv_figures(run_dir: str) -> list[tuple[str, str]]:
    """Screen captures of the section 8.3 conformers, taken in a 3D viewer.

    `extras/accessibility_3d.py` writes one `.sdf` per reactive site, holding
    the very conformer its SASA was measured on.  Opening that file in
    Discovery Studio Visualizer and capturing the screen gives a picture of the
    same structure the table argues from -- but only if the capture says which
    file it came from.  So a capture is declared in `extra/dsv_captures.json`
    with the `.sdf` it was taken from, and the caption is built here from that
    declaration plus the measured row, never typed into the image's file name.
    """
    root = _repo_root()
    decl = os.path.join(root, "extra", "dsv_captures.json")
    if not os.path.exists(decl):
        return []
    try:
        with open(decl, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return []
    rows: list[dict[str, Any]] = []
    acc = os.path.join(run_dir, "geometry", "accessibility.json")
    if os.path.exists(acc):
        try:
            with open(acc, encoding="utf-8") as fh:
                rows = json.load(fh).get("rows", [])
        except (OSError, json.JSONDecodeError):
            rows = []
    out: list[tuple[str, str]] = []
    for cap in data.get("captures", []):
        img = cap.get("file")
        if not img:
            continue
        img_path = img if os.path.isabs(img) else os.path.join(root, img)
        if not os.path.exists(img_path):
            continue
        img_path = _trim_border(img_path, os.path.join(run_dir, "figures"))
        sdf = cap.get("sdf", "")
        row = next((r for r in rows if r.get("sdf") == sdf), None)
        bits = [
            f"{cap.get('program', '3D 뷰어')}로 연 "
            f"`{sdf}`의 입체배좌."
        ]
        if row:
            bits.append(
                f"경로 {row['route']} {row['step']}단계 {row['role']}이고, 표시한 "
                f"원자는 {row['element']}{row['reactive_atom_index'] + 1}이며 "
                f"SASA {row['sasa_A2']} Å², 상대 노출도 "
                f"{row['relative_accessibility']}이다."
            )
        if cap.get("display"):
            # The declaration's sentences already end in a full stop; adding
            # one here printed "구분했다.." in the caption.
            bits.append(f"표시 방식: {cap['display'].rstrip('.')}.")
        if cap.get("note"):
            bits.append(cap["note"])
        bits.append(
            "8.3절 표의 SASA를 잰 파일과 같은 파일이므로 표의 숫자와 같은 구조다. "
            f"출처: {cap.get('source', '직접 캡처')}, 선언은 "
            "`extra/dsv_captures.json`."
        )
        out.append((img_path, " ".join(bits)))
    return out


def _in_domain_check() -> list[str]:
    """What the yield models do when the applicability gate lets them through.

    Every step of every route in this report is outside the gate, so section 5
    is a page of "예측하지 못함".  A reader has no way to tell, from that page
    alone, whether the models were run at all.  This block shows the one
    reaction the same checkpoint was run on *inside* the domain -- the 2x2 of
    section 6.3 -- so the verdict reads as a measurement and not as an excuse.
    The numbers are the file's own; nothing new is derived here.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "references", "input_sensitivity.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        sens = json.load(fh)
    best = next((g for g in sens.get("grid", [])
                 if g.get("component_order") == "학습 형식"
                 and g.get("pd_notation") == "원문 표기"), None)
    if best is None:
        return []
    return [
        "**적용범위 안에서는 같은 모델이 수율을 낸다**",
        "",
        "| 반응 | 적용범위 판정 | 실제 수율 | 같은 체크포인트의 예측 |",
        "|---|---|---|---|",
        f"| {sens['reaction']} | 적용범위 내 | "
        f"{sens['measured_yield_percent']} % | {best['predicted_percent']} % |",
        "",
        f"체크포인트는 `{sens['checkpoint']}`로 아래 경로들에 쓴 것과 같고, 입력은 "
        "학습 때와 같은 형식이다. 같은 모델을 이 보고서의 단계들에 돌린 결과가 "
        "아래의 '예측하지 못함'이며, 판정 수치는 각 경로의 적용범위 표에 있다. "
        "이 반응의 네 가지 입력 형식과 그 차이는 6.3절에 있다.",
        "",
    ]


def _sensitivity_table() -> list[str]:
    """The measured effect of input spelling on the yield model.

    The numbers come from `references/input_sensitivity.json`, which records a
    2x2 run made on the user's own machine: component order crossed with Pd
    atom notation, on one reaction that is inside the applicability domain.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "references", "input_sensitivity.json")
    if not os.path.exists(path):
        return ["입력 민감도 측정 파일이 없다. 이 절은 비워 둔다."]
    with open(path, encoding="utf-8") as fh:
        sens = json.load(fh)
    out = [
        f"체크포인트 `{sens['checkpoint']}`로, 적용범위 안의 같은 반응 1건"
        f"(실제 수율 {sens['measured_yield_percent']} %)을 네 가지로 적어 넣은 결과다.",
        "",
        "| 성분 순서 | Pd 표기 | 예측 수율 |",
        "|---|---|---|",
    ]
    for g in sens["grid"]:
        out.append(f"| {g['component_order']} | {g['pd_notation']} "
                   f"| {g['predicted_percent']} % |")
    eff = sens["effect_percentage_points"]
    out += [
        "",
        f"성분 순서만 바꿨을 때의 변화는 {eff['component_order'][0]}~"
        f"{eff['component_order'][1]} %p이고, Pd 전촉매의 원자 표기만 바꿨을 때는 "
        f"{eff['pd_notation'][0]}~{eff['pd_notation'][1]} %p다.",
        "",
        # The note already states this in full; prefixing it repeated the
        # sentence verbatim in the report.
        sens["tokenizer_check"]["note"],
        "",
        sens["conclusion"],
    ]
    return out


# A hint that forbids something gets copied into the body as a sentence that
# forbids something.  It happened twice: "표의 숫자를 다시 적지 않으며…" in the
# 4th run and "…1차가 한 줄 형식이었다고 쓰지 않음." in the 5th.  So hints say
# what to write, never what not to write, and this refuses to build a scaffold
# that breaks the rule.  General prohibitions live in writing_style.md, which
# the model reads but does not copy from.
# Only second-person prohibitions.  A statement of fact that happens to be
# negative ("어느 아민이 반응하는지 모델이 판정하지 않는다") is content, not an
# order, and belongs in a hint.
_BANNED_IN_HINT = ("말 것", "쓰지 않", "적지 않", "면 안 된다", "금지",
                   "지 말고", "지 말라", "뭉뚱그리지")


_SLOT_N = [0]


def reset_slots() -> None:
    """Restart slot numbering; render() calls this so numbers start at 1."""
    _SLOT_N[0] = 0


def slot(hint: str) -> str:
    """One prose slot, numbered so a half-finished report is countable."""
    for banned in _BANNED_IN_HINT:
        if banned in hint:
            raise SystemExit(
                f"힌트에 금지형 '{banned}'이 들어 있다. 힌트는 쓸 것만 말한다. "
                f"금지는 references/writing_style.md로 옮길 것.\n  {hint[:120]}")
    _SLOT_N[0] += 1
    return SLOT.format(n=_SLOT_N[0], hint=hint) + "\n"


def _rel(path: str, base: str) -> str:
    try:
        return os.path.relpath(path, base).replace(os.sep, "/")
    except ValueError:
        return path


def _fmt_yield(entry: dict[str, Any]) -> tuple[str, str]:
    """(value text, source text) for one step's yield."""
    headline = entry["headline_percent"]
    source = entry["headline_source"]
    if headline is None:
        return "예측하지 못함", "적용범위 밖"
    if source.startswith("drfp"):
        return f"{headline} %", "DRFP+XGBoost (B-H HTE, FullCV_01 held-out)"
    if source.startswith("rxn_yields"):
        return f"{headline} %", "Yield-BERT (B-H fine-tune)"
    return f"{headline} %", "반응 클래스 문헌 전형값"


def render(results: dict[str, Any], out_path: str, run_dir: str,
           figures: dict[str, Any] | None = None,
           models_dir: str | None = None,
           writer: str = "초안 (Claude) — Solar Pro 4 재생성 전") -> str:
    reset_slots()
    base = os.path.dirname(os.path.abspath(out_path))
    t = results["target"]
    L: list[str] = []
    a = L.append
    fig = [0]
    figures = figures or {}
    WIDTHS = {
        "engine_status": "84%",
        "yield_vs_literature": "64%",
        "applicability": "68%",
        "temperature_vs_phase": "66%",
        "model_benchmarks": "58%",
        "parity": "58%",
        "input_sensitivity": "60%",
        "condition_agreement": "80%",
        "accessibility_controls": "62%",
        "mopac_frontier": "70%",
    }

    def figure(path: str, caption: str, width: str = "80%") -> None:
        fig[0] += 1
        # The alt text is the caption's first sentence.  Cutting mid-word left
        # figures labelled with a broken fragment, so a long one is cut at the
        # last space before the limit and gets a proper ellipsis.
        # Split on sentence ends, not on every period: a caption that opens
        # with "실제 수율 73.14 %" was being cut inside the number.
        alt = re.split(r"(?<=[가-힣a-zA-Z%)])\.(?:\s|$)", caption, maxsplit=1)[0].strip()
        # 100 chars, not 70: a complete first sentence reads better than a
        # truncated one, and every caption's first sentence fits under it.
        if len(alt) > 100:
            cut = alt[:100]
            if " " in cut[60:]:
                cut = cut[:cut.rfind(" ")]
            alt = cut.rstrip(" ,·") + " …"
        a("")
        # Explicit widths: the report has a 20-page ceiling, and images placed
        # at their natural pixel size blow straight through it.
        a(f"![그림 {fig[0]}. {alt}]({_rel(path, base)}){{width={width}}}")
        a("")
        a(f"*그림 {fig[0]}. {caption}*")
        a("")

    def evidence_figure(key: str) -> bool:
        """Place one of figures.py's figures, with the caption it generated.

        The caption carries the dataset, the method and the caveats, so it is
        taken verbatim rather than re-written -- a caption the writing model
        paraphrases is a caption that can lose its evidence.
        """
        item = figures.get(key)
        if not item or not item.get("path"):
            return False
        figure(item["path"], item.get("caption", key), width=WIDTHS.get(key, "80%"))
        return True

    a(f"# {results['name']} 합성 경로 예측 보고서")
    a("")
    a(f"- **대상 물질**: {results['name']} ({t.get('formula', '')})")
    a(f"- **SMILES**: `{t.get('smiles', t['input_smiles'])}`")
    a(f"- **InChIKey**: `{t.get('inchikey', '')}`")
    # Named for what it times: the report now carries two timestamps, this
    # one and the moment the writing model filled the slots.
    a(f"- **파이프라인 실행 일시**: {results['generated_at']} "
      "(표·그림·숫자를 만든 시각)")
    ms = results.get("measured_search")
    if ms:
        a(f"- **도구 실행 환경**: {ms['environment']} — "
          f"{ms['engine']} {ms['version']} 등 예측 모델을 실제로 돌린 곳")
    a(f"- **보고서 생성 환경**: Python {results['environment']['python']}, "
      f"{results['environment']['platform']} — 표·그림·숫자를 만든 곳")
    a(f"- **문장 작성**: {writer} — `synthesis-route-report` 스킬")
    if writer.startswith("초안"):
        a("  - 제출본의 문장은 Solar Pro 4가 `scripts/solar_write.py`로 다시 생성해야 "
          "한다. 이 판의 문장은 아직 그 단계를 거치지 않았다.")
    a("- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)")
    a("")

    # ---------------------------------------------------------------- 1
    a("## 1. 물질 선정 이유")
    a("")
    a(slot("이 분자가 무엇이고 어떤 적응증·표적을 갖는지 한 문단."))
    if results["routes"]:
        figure(results["routes"][0]["figures"]["structures"]["target"],
               f"{results['name']}의 구조", width="80%")
    for line in _structure_notes(results["name"]):
        a(line)
    a(slot("구조적 특징 한 문단. 어떤 골격이고 어떤 작용기가 있는지. "
           "구조에 대한 설명은 위 '구조에서 확인한 사실' 항목 안에서만 한다. "
           "특히 어느 고리의 질소가 무엇을 활성화하는지는 그 항목대로만 쓴다."))
    a(slot("왜 이 과제의 대상으로 적합한지 한 문단. "
           "포함된 반응 종류와 그것이 시험하는 모델 능력을 연결해서 쓸 것."))
    a("")
    a("### 1.1 물성")
    a("")
    a("| 항목 | 값 |")
    a("|---|---|")
    for label, key, unit in [
        ("분자식", "formula", ""), ("분자량", "mw", " g/mol"),
        ("정확질량", "exact_mass", ""), ("cLogP", "clogp", ""),
        ("TPSA", "tpsa", " Å²"), ("수소결합 주개 (HBD)", "hbd", ""),
        ("수소결합 받개 (HBA)", "hba", ""), ("회전 가능 결합", "rotatable_bonds", ""),
        ("고리 수", "rings", ""), ("방향족 고리 수", "aromatic_rings", ""),
        ("중원자 수", "heavy_atoms", ""), ("입체중심", "stereocentres", ""),
    ]:
        a(f"| {label} | {t.get(key, '미확인')}{unit} |")
    a("")

    # ---------------------------------------------------------------- 2
    a("## 2. 사용한 모델과 실행 환경")
    a("")
    a("| 모델 | 역할 | 이번 실행에서의 상태 | GitHub |")
    a("|---|---|---|---|")
    # A long status sentence wraps the table into several lines, so the cell
    # carries a short form and the full wording follows under the table.
    details: list[tuple[str, str]] = []
    for e in results["engines"]:
        if e["available"]:
            status = "**사용함**"
        else:
            full = e["detail"]
            # The cell is a pointer, not a summary.  A truncated sentence here
            # printed as "… " and, worse, carried shell flags through pandoc's
            # smart punctuation, which turns `--` into an en dash and makes the
            # command silently wrong to copy.  The full wording goes below the
            # table, where commands can be set in code spans.
            if len(full) <= 40:
                status = f"미수행 — {full}"
            else:
                status = "미수행 — 사유는 표 아래 항목"
                details.append((e["name"], full))
        a(f"| {e['name']} | {e['role']} | {status} | {e['github']} |")
    a("")
    used = [e["name"] for e in results["engines"] if e["available"]]
    unused = [e["name"] for e in results["engines"] if not e["available"]]
    if unused:
        a(f"이번 실행에서 실제로 동작한 모델은 "
          f"{', '.join(used) if used else '없음'}이다. "
          f"{_subject(', '.join(unused))} 위 표의 사유로 목표 분자에 돌리지 못했다.")
    else:
        a(f"이번 실행에서는 {', '.join(used)} 모두 동작했다.")
    a("")
    for name, full in details:
        a(f"- **{name}** 상태(공주님 노트북 기준): {_code_spans(full)}")
    if details:
        a("")
    s = results["search"]
    ms = results.get("measured_search")
    if ms:
        a(f"경로 탐색은 두 가지로 했다. 주 결과는 **{ms['engine']} {ms['version']}**를 "
          f"실제로 돌린 것이고(명령: `{ms['command']}`, 재고 `{ms['stock']}`), "
          "대조군은 모델 가중치 없이 돌아가는 내장 템플릿 플래너다"
          f"(`{s['engine']}`, 템플릿 {s['n_templates']}종, "
          f"재고 모형 `{s['stock_model']}`, 최대 깊이 {s['max_depth']}, "
          f"확장 {s['expansions']}회).")
    else:
        a(f"경로 탐색 엔진: `{s['engine']}` (템플릿 {s['n_templates']}종, "
          f"재고 모형 `{s['stock_model']}`, 최대 깊이 {s['max_depth']}, "
          f"확장 {s['expansions']}회).")
    a("")
    a(slot("돌지 않은 모델이 보고서에 미친 영향을 한두 문장으로. "
           "사유와 설치 경위는 6.2절에서 쓰므로 여기서는 영향만 쓸 것. "
           "docs/failures.md의 내용을 요약할 것."))
    a("")

    if not results["routes"]:
        a("## 3. 결과: 경로를 찾지 못함")
        a("")
        a(f"탐색 설정(최대 깊이 {s['max_depth']}, 확장 {s['expansions']}회, "
          f"템플릿 {s['n_templates']}종) 안에서 구입 가능한 출발물질까지 도달하는 "
          "경로를 찾지 못했다.")
        a("")
        a(slot("왜 이 분자가 어려운지 분석. 고리계, 입체중심 수, "
               "템플릿 라이브러리에 없는 결합 형성을 구체적으로 지목할 것. "
               "'합성 불가'가 아니라 '이 플래너의 범위 밖'이라고 쓸 것."))
        _write(L, out_path)
        return out_path

    # ---------------------------------------------------------------- 3
    a("## 3. 합성 경로")
    a("")
    if any(r.get("measured") for r in results["routes"]):
        ms = results.get("measured_search") or {}
        raw, log = ms.get("from_raw_file", {}), ms.get("from_run_log", {})
        score = raw.get("top_state_score")
        a(f"경로 1은 **AiZynthFinder {ms.get('version', '')}를 실제로 돌려 얻은 결과**이고, "
          "경로 2 이하는 모델 가중치 없이도 돌아가는 내장 템플릿 플래너의 결과다. "
          "두 쪽을 합치지 않고 나란히 싣는다.")
        a("")
        a("| 항목 | 값 | 출처 |")
        a("|---|---|---|")
        a(f"| 찾은 경로 수 | {log.get('n_routes', '미확인')}종 | 실행 기록 |")
        a(f"| 그중 해결된 경로 | {log.get('n_solved_routes', '미확인')}종 | 실행 기록 |")
        a(f"| 저장된 상위 트리 | {raw.get('trees_saved', '미확인')}종 (전부 해결) "
          "| `imatinib/raw/aizynth_imatinib.json.gz` |")
        score_text = f"{score:.3f}" if isinstance(score, (int, float)) else "미확인"
        a(f"| 상위 경로 state score | {score_text} "
          "| `imatinib/raw/aizynth_imatinib.json.gz` |")
        a(f"| 상위 경로 전구체 | {raw.get('top_route_n_precursors', '미확인')}종 "
          f"(재고 {raw.get('top_route_n_precursors_in_stock', '미확인')}종) "
          "| 같은 파일 |")
        a(f"| 재고 모형 | {ms.get('stock', '미확인')} | 같은 파일 |")
        a("")
        a(slot("AiZynthFinder가 찾은 경로가 왜 그럴듯한지 한 문단. "
               "state score와 전구체 재고 여부를 근거로 쓸 것."))
        a("")
    for route in results["routes"]:
        tag = ("AiZynthFinder 실측" if route.get("measured")
               else "내장 템플릿 플래너")
        a(f"### 3.{route['rank']} 경로 {route['rank']} — {route['n_steps']}단계 ({tag})")
        a("")
        a(slot(f"경로 {route['rank']}의 전략을 한 문단으로. "
               "몇 단계이고 어떤 순서로 골격을 세우는지."))
        if route["figures"].get("tree"):
            figure(route["figures"]["tree"],
                   f"경로 {route['rank']}의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 "
                   "화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 "
                   "적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다",
                   # The measured route's tree is the report's main structure
                   # figure and stays large; the two control routes are read
                   # for shape, not for reading every condition off the page.
                   width="82%" if route.get("measured") else "58%")
        a(f"**출발물질 {len(route['starting_materials'])}종**: "
          + ", ".join(f"`{x}`" for x in route["starting_materials"]))
        a("")
        if route["rank"] == 1 and route["figures"]["structures"].get("starting_materials"):
            figure(route["figures"]["structures"]["starting_materials"],
                   f"경로 {route['rank']}의 출발물질", width="76%")
        if route.get("measured"):
            a("| 단계 | 반응 | 반응군 | 확장 정책 확률 | AiZynth 자체 분류 |")
            a("|---|---|---|---|---|")
            for st in route["steps"]:
                a(f"| {st['index']} | {st['template_name']} | `{st['rxn_class']}` "
                  f"| {st['policy_probability']:.4f} | {st['aizynth_reaction_class']} |")
            a("")
            a("반응군 열은 이 스킬이 변환을 읽고 붙인 분류다. AiZynthFinder의 자체 "
              "분류기는 두 단계 모두 `0.0 Unrecognized`를 돌려주었으므로, 반응군 이름을 "
              "AiZynthFinder가 말한 것처럼 적지 않는다.")
            a("")
        else:
            a("| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |")
            a("|---|---|---|---|")
            for st in route["steps"]:
                a(f"| {st['index']} | {st['template_name']} | `{st['rxn_class']}` "
                  f"| {st['template_reliability']} |")
            a("")
        if route["rank"] == 1:
            a("각 단계의 반응 SMILES는 실행 결과물의 `results.json`에 있다.")
            a("")
        if not route.get("measured"):
            # A cross-check route gets its evidence in one compact list rather
            # than a subsection per step.  The tree above already shows the
            # sequence, and the 20-page limit is the binding constraint.
            for i, st in enumerate(route["steps"]):
                a(f"- **단계 {st['index']}** 근거: {st['note']} (문헌: {st['refs']})")
            a("")
            a(slot(f"경로 {route['rank']}의 각 단계에서 무엇이 무엇을 공격해 어떤 결합이 "
                   "생기는지를 한 문단으로. 단계마다 한두 문장이면 된다."))
            a("")
            continue
        scheme_widths = _scheme_widths(route)
        for i, st in enumerate(route["steps"]):
            a(f"#### 단계 {st['index']}: {st['template_name']}")
            a("")
            figure(route["figures"]["steps"][i]["path"],
                   f"경로 {route['rank']} 단계 {st['index']}. {st['template_name']}",
                   width=scheme_widths[i])
            a("- 반응물: " + ", ".join(species_name(r) for r in st["reactants"]))
            a(f"- 생성물: {species_name(st['product'])}")
            a(f"- 화학적 근거: {st['note']}")
            a(f"- 문헌: {st['refs']}")
            a("")
            hint = (f"단계 {st['index']}을 한 문단으로 설명. "
                    "무엇이 무엇을 공격해 어떤 결합이 생기는지. "
                    "**화학종은 위 '반응물'·'생성물' 줄의 이름으로만 부를 것.** "
                    "그 줄에 이름이 없는 화학종은 SMILES로 가리킨다.")
            if any(r.count("N)") + r.count("(N") >= 2 for r in st["reactants"]):
                hint += (" 반응물에 아민이 둘 있으므로, **어느 아민이 반응하는지 "
                         "경로 탐색도 조건 추천도 판정하지 않는다**는 사실을 반드시 "
                         "쓸 것. 8.4절 원자매핑만이 그 판단의 근거다.")
            a(slot(hint))
            a("")
    if len(results["routes"]) > 1:
        a("### 3.N 경로 비교")
        a("")
        a("| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |")
        a("|---|---|---|---|---|")
        for r in results["routes"]:
            rel = ("AiZynthFinder 실측" if r.get("measured")
                   else f"내장 템플릿 플래너 (평균 신뢰도 {r['mean_template_reliability']})")
            overall = r["yields"]["overall_percent"]
            a(f"| {r['rank']} | {r['n_steps']} | {rel} "
              f"| {f'{overall} %' if overall is not None else '내지 않음'} "
              f"| {len(r['starting_materials'])} |")
        a("")
        a("전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 "
          "밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.")
        a("")
        a(slot("어느 경로를 추천하는지와 그 이유. 단계 수, 출발물질 접근성, "
               "탐색 근거, 공정 위험 네 가지다. 수율은 근거에서 빠지는데, "
               "그 까닭은 「모든 단계가 적용범위 밖이라 모델 수율이 없다」이다."))
        a("")

    # ---------------------------------------------------------------- 4
    a("## 4. 합성 조건")
    a("")
    for route in results["routes"]:
        a(f"### 4.{route['rank']} 경로 {route['rank']}의 조건")
        a("")
        if route.get("measured") and route["conditions"]:
            first = route["conditions"][0]
            a(f"출처: {first['source']}. 두 모형의 순위는 각자의 것이고 하나로 합치지 "
              "않았다. 모형 열이 어느 쪽의 순위인지를 가리킨다.")
            a("")
            for _tool, block in _condition_blocks(first):
                if block.get("note"):
                    a(f"- {_tool}: {block['note']}")
            a("")
        for i, st in enumerate(route["steps"]):
            cond = route["conditions"][i]
            if route.get("measured"):
                a(f"**단계 {st['index']} — {st['template_name']}**")
                a("")
                a("| 모형 | 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) |")
                a("|---|---|---|---|---|---|---|")
                for tool, block in _condition_blocks(cond):
                    short = tool.split()[0]
                    for j, c in enumerate(block["rows"], 1):
                        a(f"| {short} | {j} | {c['reagent']} | {c['catalyst']} "
                          f"| {c['base']} | {c['solvent']} | {_temp_cell(c)} |")
                a("")
                for n in cond["notes"]:
                    a(f"- 주의: {n}")
                for al in cond["alerts"]:
                    a(f"- 기질 경고: {al}")
                a("")
                continue
            a(f"**단계 {st['index']} — {st['template_name']}** "
              f"(출처: {cond['source']})")
            a("")
            blocks = _condition_blocks(cond)
            # The measured route carries the full ranking from each tool.  The
            # cross-check routes get their top entry only: their conditions come
            # from the built-in knowledge base, not from a model run, and the
            # report has a 20-page limit to keep.
            limit = None if route.get("measured") else 1
            for tool, block in blocks:
                if len(blocks) > 1:
                    a(f"*{tool}*")
                    a("")
                a("| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |")
                a("|---|---|---|---|---|---|---|---|")
                for j, c in enumerate(block["rows"][:limit], 1):
                    a(f"| {j} | {c['reagent']} | {c['catalyst']} | {c['base']} | {c['solvent']} "
                      f"| {c['temperature_c']} | {c['time_h']} | {c['atmosphere']} |")
                a("")
                if block.get("note"):
                    a(f"- {block['note']}")
                    a("")
                if limit and len(block["rows"]) > limit:
                    a(f"- 2순위 이하 {len(block['rows']) - limit}건은 "
                      "실행 결과물의 근거 묶음(evidence)에 있다.")
                    a("")
            for c in (cond.get("conditions", []) if route.get("measured") else []):
                if c.get("rationale"):
                    a(f"- 선택 근거: {c['rationale']}")
            for n in cond["notes"]:
                a(f"- 주의: {n}")
            for al in cond["alerts"]:
                a(f"- 기질 경고: {al}")
            a("")
    # The tables above put the two models side by side; this shows what the
    # tables cannot, which is that at step 1 they are not ranking variants of
    # one reaction but proposing two different chemistries.
    shown = evidence_figure("condition_agreement")
    a(slot("조건 전반에 대한 해석 한 문단. 기질 경고가 조건 선택을 어떻게 "
           "제약하는지 구체적으로."
           + (" 두 모형의 1순위가 어떻게 다른지, 그 차이가 학습 자료 차이에서 "
              "오는 것임을 위 그림을 가리키며 함께 쓸 것. 두 모형의 우열은 "
              "이 결과로 가릴 수 없다는 점까지가 결론이다." if shown else "")))
    a("")
    # The instruction that used to stand here ("ASKCOS·Parrot을 실행했다면 …")
    # was addressed to the writing model but emitted as body text, so the
    # report told its reader to do things.  Both of its rules are now in the
    # code instead: _condition_blocks keeps each tool's ranking in its own
    # 모형 rows rather than merging them, and _temp_cell prints ASKCOS's raw
    # kelvin beside the converted value.

    # ---------------------------------------------------------------- 5
    a("## 5. 산출율")
    a("")
    for line in _in_domain_check():
        a(line)
    for route in results["routes"]:
        a(f"### 5.{route['rank']} 경로 {route['rank']}")
        a("")
        a("**수율 모델의 출력**")
        a("")
        a("| 단계 | 반응 | 모델 수율 | 낸 모델 |")
        a("|---|---|---|---|")
        priors: list[tuple[Any, dict[str, Any]]] = []
        for i, st in enumerate(route["steps"]):
            est = route["yields"]["per_step"][i]
            modelled = (est["headline_percent"] is not None
                        and est["headline_source"] != "reaction-class prior")
            if modelled:
                a(f"| {st['index']} | {st['template_name']} "
                  f"| {est['headline_percent']} % | {est['headline_source']} |")
            else:
                a(f"| {st['index']} | {st['template_name']} | 예측하지 못함 | — |")
                prior = next((e for e in est["estimates"]
                              if e["source"] == "reaction-class prior"), None)
                if prior:
                    priors.append((st, prior))
        a("")
        overall = route["yields"]["overall_percent"]
        if overall is not None:
            a(f"단계별 모델 수율을 곱한 전체 수율은 **{overall} %**다. "
              f"{route['yields']['comment']}")
        else:
            a(f"**전체 수율은 내지 않았다.** {route['yields']['comment']}")
        a("")
        if priors and route["rank"] != 1:
            # The prior table is shown once, on the recommended route.  Repeating
            # it per route spends a page on numbers the report has already said
            # are not predictions.
            a(f"이 경로의 {len(priors)}단계에 해당하는 반응군 전형값은 "
              "`references/class_priors.json`에 있다. 모델 출력이 아니고 값마다 "
              "서지를 달 수 없어 본문에 옮기지 않는다.")
            a("")
            priors = []
        if priors:
            # The numbers in class_priors.json are textbook/review ranges
            # collected per reaction class; the file carries a general reading
            # list but no author-journal-year-volume-page citation behind any
            # single value.  A number in this report has to be traceable to a
            # source, so these stay in the file and out of the report rather
            # than appearing with a filename where a citation belongs.
            a(f"이 경로의 {len(priors)}단계에 해당하는 반응군 전형값은 "
              "`references/class_priors.json`에 있다. 모델 출력이 아니고 값마다 "
              "서지를 달 수 없어 본문에 옮기지 않는다.")
            a("")
        if route["rank"] == 1:
            lit_rows = _literature_yield_table(route)
            for line in lit_rows:
                a(line)
            if lit_rows:
                a("")
            a(slot("이 경로의 단계들이 왜 수율 모델의 적용범위 밖인지, 그래서 전체 수율을 "
                   "내지 않았다는 사실이 무엇을 뜻하는지 한 문단. 문헌 보고값이 있는 "
                   "단계라도 출발물질이나 이탈기가 다르면 직접 비교할 수 없다는 점도 함께. "
                   "5절 첫 표의 적용범위 안 반응에서는 같은 체크포인트가 수율을 냈고 "
                   "이 경로에서는 판정만 냈다는 대비를 한 문장으로 쓸 것."))
            a("")
        if not route.get("measured"):
            verdicts = []
            for i, st in enumerate(route["steps"]):
                ests = route["yields"]["per_step"][i]["estimates"]
                drfp = next((e for e in ests if e["source"].startswith("drfp")), None)
                verdicts.append(bool(drfp and drfp.get("applicability", {}).get("in_domain")))
            if not any(verdicts):
                a(f"이 경로의 {len(verdicts)}단계도 모두 적용범위 밖이다. "
                  "단계별 판정 수치는 실행 결과물의 `results.json`에 있다.")
                a("")
                a(slot("적용범위 판정 결과를 한 문단으로 해설. "
                       "반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것. "
                       "이 경로의 단계는 모두 적용범위 **밖**이고 그래서 모델 수율이 "
                       "**없다**. 그 사실은 「적용범위 밖이라 모델 수율이 없다」로 쓴다."))
                a("")
                continue
        a("#### 적용범위 판정")
        a("")
        a("| 단계 | 성분 구성 검사 | 최대 Tanimoto | 판정 |")
        a("|---|---|---|---|")
        for i, st in enumerate(route["steps"]):
            ests = route["yields"]["per_step"][i]["estimates"]
            drfp = next((e for e in ests if e["source"].startswith("drfp")), None)
            if drfp is None:
                a(f"| {st['index']} | 모델 미실행 | — | 판정 불가 |")
                continue
            app = drfp.get("applicability", {})
            comp = app.get("component_check", {})
            comp_text = ("통과" if comp.get("in_domain")
                         else f"불일치 {len(comp.get('unknown_components', []))}개")
            a(f"| {st['index']} | {comp_text} | {drfp.get('nearest_training_tanimoto')} "
              f"| {'적용범위 내' if app.get('in_domain') else '적용범위 밖 — 예측하지 못함'} |")
        a("")
        if route.get("measured"):
            a("")
            a("**실제로 돌린 수율 모델이 무엇을 돌려주었는가**")
            a("")
            a("| 단계 | 모델 | 원시 출력 | 보고서에 수율로 썼는가 | 사유 |")
            a("|---|---|---|---|---|")
            for i, st in enumerate(route["steps"]):
                for est in route["yields"]["per_step"][i]["estimates"]:
                    if est["source"] == "reaction-class prior":
                        continue
                    raw = est.get("raw_value_percent")
                    raw_text = f"{raw:.1f} %" if isinstance(raw, (int, float)) else "없음"
                    used = "아니오" if est.get("not_predicted") else "예"
                    # The reason goes in a narrow table cell, so it is cut at
                    # the first sentence.  The full text stays in results.json
                    # and in the applicability table above.
                    why = (est.get("penalties") or [est.get("comment", "")])[0]
                    why = why.split(". ")[0].rstrip(".")
                    if len(why) > 70:
                        why = why[:68].rstrip() + "…"
                    a(f"| {st['index']} | {est['source']} | {raw_text} | {used} | {why} |")
            a("")
            a("원시 출력 열의 값은 **수율이 아니다.** 적용범위 밖에서 모델이 그래도 "
              "내놓은 숫자이며, 그 숫자를 수율로 옮겨 적지 않았다는 사실을 남기려고 "
              "싣는다. 두 모델 모두 Buchwald-Hartwig HTE 격자로만 학습했으므로 "
              "같은 게이트를 지난다.")
            a("")
        if route["rank"] == 1:
            evidence_figure("applicability")
        a(slot("적용범위 판정 결과를 한 문단으로 해설. "
               "반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것. "
               "그 사실은 「적용범위 밖이라 모델 수율이 없다」로 쓴다."))
        a("")

    # ---------------------------------------------------------------- 6
    a("## 6. AI 모델의 성능과 한계")
    a("")
    a("### 6.1 모델별 정량 성능")
    a("")
    for line in _benchmark_table(models_dir):
        a(line)
    a("")
    evidence_figure("model_benchmarks")
    evidence_figure("parity")
    a(slot("HTE 평판 자료와 ELN 실험 기록 자료의 성능 차이가 무엇을 뜻하는지 한 문단. "
           "같은 지문·같은 계열 모델인데 왜 그렇게 다른지. "
           "두 자료가 다르므로 이 비교로 말할 수 있는 것은 자료의 난이도 차이까지라는 "
           "점을 분명히 할 것."))
    a("")
    a("### 6.2 실패 사례와 설치 우회")
    a("")
    a(slot("docs/failures.md 의 항목을 정리. 무엇이 / 어느 단계에서 / 원문 오류 / "
           "보고서에서 빠진 내용 / 대안 순으로. **다음을 모두 포함할 것**: "
           "가중치 내려받기 호스트 차단(zenodo·dropbox·drive), aizynthfinder 설치 중 "
           "numpy 충돌과 그 해결, 내려받은 파일이 HTML이어서 난 BadGzipFile, "
           "적용범위 게이트가 한쪽 모델에만 걸려 있던 버그, SynthEx 미수행. "
           "SynthEx의 사유는 이 절에서 한 번만 쓴다."))
    a("")
    for line in _install_deviations():
        a(line)
    a("### 6.3 입력 표기에 대한 민감도")
    a("")
    for line in _sensitivity_table():
        a(line)
    a("")
    evidence_figure("input_sensitivity")
    a(slot("위 표와 그림을 해설. 같은 반응, 같은 체크포인트인데 입력 문자열을 "
           "어떻게 적느냐에 따라 예측값이 움직인다는 사실과, 그 원인이 성분 순서지 "
           "원자 표기가 아니라는 점을 쓸 것. 반응 한 건의 결과이므로 결론은 "
           "「표기에 민감하다」까지다. 토크나이저 문제가 아님을 확인한 사실도 함께 쓸 것."))
    a("")

    a("### 6.4 구조적 한계")
    a("")
    a(slot("최소한 다음을 다룰 것: 템플릿 기반 탐색의 범위 한계와 "
           "파클리탁셀에서 경로 탐색이 실패한 사례, "
           "재고 모형이 실제 카탈로그가 아니라는 점, 수율 모델의 좁은 적용범위, "
           "위치·입체선택성과 보호기 전략을 아무 모델도 검사하지 않는다는 점, "
           "조건 추천이 기질 특이적이지 않고 반응 종류 수준이라는 점."))
    a("")

    # ---------------------------------------------------------------- 7
    a("## 7. 결론")
    a("")
    a(slot("추천 경로와 이유. 근거는 단계 수와 출발물질 접근성과 탐색 근거이고, "
           "수율이 근거에서 빠지는 까닭은 「모든 단계가 "
           "적용범위 밖이라 모델 수율이 없다」이다."))
    a(slot("실험자가 먼저 확인해야 할 것."))
    a(slot("모델 출력 중 그대로 믿어도 되는 부분과 문헌 확인이 필요한 부분."))
    a("")

    # ---------------------------------------------------------------- 8
    a("## 8. 추가 분석")
    a("")
    for title, hint, artefact in [
        ("8.1 EPI Suite 끓는점·녹는점과 반응 온도",
         "위 표를 해설. 각 단계 온도에서 물질이 액체인지 고체인지, 날아갈 위험이 있는지. "
         + _episuite_provenance_hint(run_dir)
         + " 해설에 쓰는 값은 위 표에 있는 것뿐이다."
         + _species_count_hint(run_dir),
         os.path.join(run_dir, "episuite", "estimates.csv")),
        ("8.2 MOPAC 양자 계산",
         "위 표를 해설. pKa 판정 열의 뜻을 설명할 것: O–H 자리만 PM6로 계산하고 "
         "N–H는 '계산 불가', 둘 다 없으면 '해당 없음'이다. "
         + _mopac_hint(run_dir),
         os.path.join(run_dir, "mopac", "summary.csv")),
        ("8.3 3차원 구조와 반응물 접근성",
         "위 표를 해설. 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이고 "
         "0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 단일 입체배좌 "
         "하나만 본 결과라는 한계와, 이 지표가 무엇을 잡아내는지 확인한 대조군"
         "(아닐린, 2,6-다이메틸아닐린, 다이-tert-뷰틸 계열)의 결과를 함께 쓸 것. "
         "대조군 수치는 references/accessibility_validation.json에 있다. "
         + _accessibility_value_hint(run_dir)
         + _dsv_hint(run_dir),
         os.path.join(run_dir, "geometry", "accessibility.csv")),
        ("8.4 원자매핑으로 본 단계별 신뢰도",
         "위 표를 해설. 결합이 바뀐 원자가 무엇을 뜻하는지, 특히 1단계와 2단계가 "
         "서로 다른 아닐린 질소를 쓴다는 점을 쓸 것. 신뢰도는 모델이 낸 값이며 "
         "이 보고서가 보정하지 않았다는 점도 함께. 한 문단.",
         os.path.join(run_dir, "mapping", "atom_mapping.json")),
        ("8.5 하네스별 결과물 비교",
         "위 표를 해설. 표와 숫자는 하네스가 달라도 같아야 하고 문장의 길이와 어조는 "
         "달라도 된다는 점을 쓸 것. 자리 표시가 HTML 주석이던 때 작성 모델이 그것을 "
         "지우지 못해 실패했고, 눈에 보이는 한 줄 형식으로 바꾼 뒤의 회차가 한 번에 "
         "통과했다는 것이 표가 보여주는 변화다. 어느 회차가 어느 형식이었는지는 "
         "한 줄 형식을 처음 쓴 회차는 표에서 그 뒤에 처음 성공한 회차다. "
         + _harness_comparison_hint(),
         None),
    ]:
        a(f"### {title}")
        a("")
        if title.startswith("8.1"):
            evidence_figure("temperature_vs_phase")
            for line in _csv_table(
                os.path.join(run_dir, "episuite", "estimates.csv"),
                # MW dropped to make room for 출처: once part of the table is a
                # real EPI Suite lookup and part is still the group-contribution
                # surrogate, which is which matters more than the mass.  The
                # headers no longer say "추정" for the same reason.
                ([("step", "단계"), ("smiles", "화학종"),
                  ("mp_c", "녹는점 (°C)"), ("bp_c", "끓는점 (°C)"),
                  ("step_temperature_c", "반응온도 (°C)"),
                  ("source", "출처")]
                 # 기여도 적용률 only means something for a surrogate row; with
                 # every row looked up the column is a constant 1.0.
                 if _episuite_counts(run_dir)[0] == _episuite_counts(run_dir)[1]
                 else [("step", "단계"), ("smiles", "화학종"),
                       ("mp_c", "녹는점 (°C)"), ("bp_c", "끓는점 (°C)"),
                       ("step_temperature_c", "반응온도 (°C)"),
                       ("group_coverage", "기여도 적용률"),
                       ("source", "출처")]), route="1"):
                a(line)
            for line in _episuite_source_legend(run_dir):
                a(line)
        elif title.startswith("8.2"):
            for line in _mopac_validation_table():
                a(line)
            for line in _csv_table(
                os.path.join(run_dir, "mopac", "summary.csv"),
                [("name", "구조"), ("status", "상태"),
                 ("heat_of_formation_kcal", "생성열 (kcal/mol)"),
                 ("homo_ev", "HOMO (eV)"), ("lumo_ev", "LUMO (eV)"),
                 ("dipole_debye", "쌍극자 (D)"), ("pka_verdict", "pKa 판정")]):
                a(line)
            for line in _mopac_provenance(run_dir):
                a(line)
            evidence_figure("mopac_frontier")
        elif title.startswith("8.5"):
            for line in _harness_table():
                a(line)
        elif title.startswith("8.4"):
            for line in _atom_mapping_table(run_dir):
                a(line)
        elif title.startswith("8.3"):
            for line in _csv_table(
                os.path.join(run_dir, "geometry", "accessibility.csv"),
                [("step", "단계"), ("role", "역할"), ("element", "원자"),
                 ("neighbours_within_5A", "5 Å 내 이웃"),
                 ("sasa_A2", "SASA (Å²)"), ("reference_sasa_A2", "기준 SASA (Å²)"),
                 ("relative_accessibility", "상대 노출도")], route="1"):
                a(line)
            # The section's one sentence of interpretation ("노출됨은 tert-뷰틸급
            # 장애가 없다는 뜻") is a control-panel result, so the panel is shown
            # rather than asserted.
            evidence_figure("accessibility_controls")
            for dsv_path, dsv_caption in _dsv_figures(run_dir):
                figure(dsv_path, dsv_caption, width="54%")
        if artefact and os.path.exists(artefact):
            # The body names the file, not the path it happened to sit at in
            # this run: a reader opening the repository should not be sent to
            # a directory that only existed on the machine that built this.
            a(f"원자료: 실행 결과물의 `{os.path.basename(artefact)}`")
            a("")
        elif artefact:
            # Reader-facing fact only.  The instruction that used to ride along
            # here ("실행하지 않았다면 그 사실을 쓰고 …") is for the writing
            # model, so it belongs in the WRITE hint below, not in the body.
            a(f"> 이 분석은 실행되지 않았다. `{os.path.basename(artefact)}`가 없다.")
            a("")
            hint = ("이 분석을 실행하지 못했다는 사실과 그 뜻을 한 문단. "
                    "수치 자리는 비워 둔 채로 해설한다. " + hint)
        a(slot(hint))
        a("")

    a("## 부록 A. 실행 명령")
    a("")
    ms = results.get("measured_search")
    if ms:
        a("경로 탐색 (집 노트북 WSL, conda `aizynth-env`):")
        a("")
        a("```bash")
        a(ms["command"])
        a("```")
        a("")
        a("원본 출력은 `imatinib/raw/`에 그대로 두었다.")
        a("")
    a("보고서 생성 (저장소 최상위에서, SMILES는 위와 같다):")
    a("")
    a("```bash")
    a("python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \\")
    a(f"  --smiles \"<위 SMILES>\" --name \"{results['name']}\" "
      f"--out runs/{os.path.basename(run_dir.rstrip('/'))} --measured imatinib")
    a("```")
    a("")
    a(f"이 실행의 소요 시간: {results['runtime_seconds']} 초. 조건·수율 모형의 호출 "
      "경로와 체크포인트는 `SKILL.md`의 3절 표에, 나머지 단계는 `report/README.md`에 있다.")
    a("")
    # Appendix B is gone.  Every reaction SMILES is in results.json, and each
    # step of route 1 already has its own reaction scheme in section 3, so the
    # appendix repeated what the report shows twice -- at the cost of the page
    # that section 4's condition-comparison figure now uses.
    a("## 부록 B. 참고 문헌")
    a("")
    seen: list[str] = []
    for route in results["routes"]:
        for st in route["steps"]:
            if st["refs"] not in seen:
                seen.append(st["refs"])
    a("문헌 — " + " · ".join(r.rstrip(".") for r in seen) + ".")
    a("")
    # The six repository URLs live in the model table of section 2, with each
    # model's role beside them.  Neither the list nor a pointer to it belongs
    # here: both cost a page the report does not have, and the table is two
    # pages into the document where a reader meets it first anyway.

    _write(L, out_path)
    return out_path


def _code_spans(text: str) -> str:
    """Wrap shell fragments in a sentence in backticks.

    pandoc's smart punctuation rewrites `--flag` as an en dash in running text,
    so a command copied out of the report fails.  Inside a code span it is left
    alone.
    """
    return re.sub(r"(?<![`\w])((?:uv|pip|conda|python3?|git|docker)\s[^,，()]*)",
                  lambda m: "`" + m.group(1).rstrip() + "`", text)


def _temp_cell(c: dict[str, Any]) -> str:
    """The temperature cell, with ASKCOS's raw kelvin beside the conversion.

    ASKCOS reports kelvin.  Showing only the converted number asks the reader
    to trust an arithmetic step they cannot see; the raw value lets them check
    it against `imatinib/raw/askcos_raw.json`.
    """
    text = str(c.get("temperature_c"))
    raw_k = c.get("temperature_k_raw")
    return f"{text} ({raw_k:g} K)" if raw_k is not None else text


def _install_deviations() -> list[str]:
    """Tools installed some way other than the documented one.

    Generated from `docs/install_deviations.json` rather than left to the
    writing model: the whole point of the entry is that someone reproducing
    the work needs the exact commands, and a paraphrased command is useless.
    """
    path = os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", "..", "docs", "install_deviations.json"))
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        items = json.load(fh).get("deviations", [])
    if not items:
        return []
    out = ["**공식 설치 방법과 다르게 설치한 도구**", ""]
    for d in items:
        out.append(f"- **{d['tool']}** — {d['official']} {d['used']} {d['why']}")
        out.append("  절차: " + " → ".join(f"`{x}`" if "`" not in x else x
                                          for x in d["steps"]))
        if d.get("caveats"):
            out.append("  이 경로에서 확인한 것: " + "; ".join(d["caveats"]) + ".")
        if d.get("verified"):
            out.append(f"  {d['verified']}")
    out.append("")
    return out


def _harness_comparison_hint() -> str:
    """What the 8.5 slot can say about the runs that were compared line by line.

    `compare_writers.py` checks one claim: the generated lines are identical
    across harnesses and only the prose differs.  When the table holds runs
    that were compared that way, the writer is given the figures so the
    sentence rests on the comparison rather than on the table's wording.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "..", "..", "docs", "harness_runs.json")
    path = os.path.normpath(path)
    if not os.path.exists(path):
        return ""
    try:
        with open(path, encoding="utf-8") as fh:
            runs = json.load(fh).get("runs", [])
    except (OSError, json.JSONDecodeError):
        return ""
    compared = [r for r in runs if r.get("generated_lines_matched")]
    if len(compared) < 2:
        return ""
    bits = ", ".join(
        f"{r.get('harness')} {r.get('prose_chars'):,}자" for r in compared
        if r.get("prose_chars"))
    n_lines = compared[0]["generated_lines_matched"]
    return (f"서로 다른 하네스로 채운 결과물 {len(compared)}개를 뼈대와 한 줄씩 "
            f"대조한 결과도 쓸 것: 생성 줄 {n_lines}개가 모두 같았고 문장 길이만 "
            f"달랐다({bits}). 대조는 `compare_writers.py`가 했다.")


def _harness_table() -> list[str]:
    """The harness comparison table, built from docs/harness_runs.json.

    This used to be the writing model's own table.  A table of counts and
    timings is a number, and numbers in this report come from a file, not
    from a model: the writer now only explains what the rows mean.
    """
    path = os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", "..", "docs", "harness_runs.json"))
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        runs = json.load(fh).get("runs", [])
    if not runs:
        return []
    # No 소요 column: only one run was timed, and an "미확인" column three
    # rows deep costs a line of the page for nothing.
    # Chronological, and with the time of day: two of these runs happened on
    # the same date and failed for different reasons, so the date alone does
    # not identify a row.
    runs = sorted(runs, key=lambda r: (r.get("date", ""), r.get("time", "")))
    out = ["| 하네스 | 회차 | 실행 시각 | 결과 |", "|---|---|---|---|"]
    for r in runs:
        # "upstage/solar-pro4" wraps the column onto a second line in the
        # docx; the provider is already in section 2's model table.
        model = r.get("model", "").split("/")[-1]
        name = f"{r.get('harness', '')} + {model}".strip(" +")
        result = r.get("result", "")
        calls = r.get("tool_calls") or {}
        if calls:
            call_text = ", ".join(f"{k} {v}" for k, v in calls.items())
            result = f"성공 — {r['elapsed_text']}, 도구 {r['tool_calls_total']}회({call_text})"
        when = r.get("date", "")
        if r.get("time"):
            when += f" {r['time']}"
        out.append(f"| {name} | {r.get('run', '')} | {when} | {result} |")
    out.append("")
    note = json.load(open(path, encoding="utf-8")).get("_not_run")
    # The table cannot contain the run that is writing this very report, so
    # the report says so instead of pretending otherwise.
    tail = ("원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 "
            "실행 직전까지의 기록이다.")
    if note:
        tail += " " + note
    out.append(tail)
    out.append("")
    return out


_NAMES: dict[str, str] | None = None


def species_name(smiles: str) -> str:
    """The name of a species, from references/species_names.json.

    Without this the writing model names the molecules itself, and in the 4th
    run it called a 1,3-diamine "아닐린" and the amide intermediate
    "N-페닐벤즈아마이드".  Neither is what the SMILES says.  An unnamed species
    gets its SMILES, never a guess.
    """
    global _NAMES
    if _NAMES is None:
        path = os.path.normpath(os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..", "references", "species_names.json"))
        try:
            with open(path, encoding="utf-8") as fh:
                _NAMES = json.load(fh).get("names", {})
        except OSError:
            _NAMES = {}
    name = _NAMES.get(smiles)
    return f"{name} (`{smiles}`)" if name else f"`{smiles}`"


def _structure_notes(target_name: str) -> list[str]:
    """Structural facts for the target, read from references/target_facts.json.

    The writing model wrote that "the pyridine nitrogen activates pyrimidine
    C2" in section 1 while section 3 had it right.  A structural claim is a
    fact with a source like any other, so it comes from the file.
    """
    path = os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "references", "target_facts.json"))
    try:
        with open(path, encoding="utf-8") as fh:
            targets = json.load(fh).get("targets", [])
    except OSError:
        return []
    for t in targets:
        if t.get("name") == target_name and t.get("structure_notes"):
            out = ["구조에서 확인한 사실", ""]
            for n in t["structure_notes"]:
                out.append(f"- {n['claim']}")
            out.append("")
            return out
    return []


def _png_width(path: str) -> int | None:
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover
        return None
    try:
        with Image.open(path) as img:
            return img.width
    except OSError:
        return None


def _scheme_widths(route: dict, cap: int = 86) -> list[str]:
    """Display widths that give every step the same atom size.

    The schemes are drawn at a fixed bond length, so a wider reaction makes a
    wider image.  Printing them all at the same percentage would shrink the
    wider one -- step 2's labels smudged that way.  Scaling each by its own
    pixel width keeps the chemistry the same size on the page.
    """
    steps = route.get("figures", {}).get("steps", [])
    widths = [_png_width(st["path"]) for st in steps]
    widest = max((w for w in widths if w), default=None)
    if not widest:
        return [f"{cap}%"] * len(steps)
    return [f"{max(40, round(cap * w / widest))}%" if w else f"{cap}%"
            for w in widths]


def _atom_mapping_table(run_dir: str) -> list[str]:
    """RXNMapper's atom map per step: confidence and which atoms changed bonds.

    The mapped SMILES themselves are too long for the page; what the reader
    needs is the confidence and the identity of the atoms that reacted, which
    is the regiochemical call nothing else in this pipeline makes.
    """
    path = os.path.join(run_dir, "mapping", "atom_mapping.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if data.get("_status") != "실행함":
        return ["> RXNMapper를 돌리지 않았다. "
                f"사유: {data.get('_reason', '미확인')}", ""]
    out = ["| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |", "|---|---|---|---|"]
    for r in data["steps"]:
        # The full template name wraps over two lines in the docx and the
        # scheme in section 3 already carries it; the short name is enough here.
        name = r["reaction"].split("(")[0].strip()
        out.append(f"| {r['step']} | {name} | {r['confidence']} "
                   f"| {r['reacting_summary']} |")
    out.append("")
    out.append("`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 "
               "얻었다는 뜻이다.")
    out.append("")
    return out


def _cell(key: str, value: str | None) -> str:
    """One table cell, with the provenance column written in Korean.

    `source` is an internal tag (`episuite-lookup`, `surrogate`); the report is
    read by a person, so the cell says what it means.
    """
    text = (value or "—").strip() or "—"
    if key == "source":
        if text == "episuite-lookup":
            return "EPI Suite 조회"
        if text.startswith("episuite-lookup ("):
            return "EPI Suite 조회 " + text[text.index("(") :]
        if text == "surrogate":
            return "대체 추정"
    return text


def _csv_table(path: str, columns: list[tuple[str, str]],
               route: str | None = None) -> list[str]:
    """Render selected columns of an extras CSV as a Markdown table.

    These tables hold measured or estimated values, so they are generated here
    rather than left to the writing model to copy -- a transcribed table is a
    table with a typo in it.  Only the interpretation is left as prose.
    """
    if not os.path.exists(path):
        return [f"> 이 분석의 원자료 `{os.path.basename(path)}`가 없다.", ""]
    rows: list[list[str]] = []
    with open(path, encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            if route is not None and rec.get("route") not in (None, route):
                continue
            rows.append([_cell(key, rec.get(key)) for key, _ in columns])
    if not rows:
        return [f"> `{os.path.basename(path)}`에 해당하는 행이 없다.", ""]
    head = [label for _, label in columns]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    out.append("")
    return out


def _episuite_counts(run_dir: str) -> tuple[int, int]:
    """(rows taken from a real EPI Suite lookup, rows in the table).

    EPI Suite is a Windows desktop program with no API, so the lookup file is
    filled in by hand, one species at a time.  The report therefore has to be
    able to say "part of this table is a lookup and part is still a surrogate"
    rather than claiming either one for the whole table.
    """
    path = os.path.join(run_dir, "episuite", "estimates.json")
    if not os.path.exists(path):
        return (0, 0)
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    # Only route 1: the 8.1 table and figure show that route alone, so a count
    # over every route would not match what the reader is looking at.
    rows = [r for r in data.get("rows", []) if r.get("route") == 1]
    looked_up = sum(1 for r in rows
                    if str(r.get("source", "")).startswith("episuite-lookup"))
    return (looked_up, len(rows))


def _episuite_provenance_hint(run_dir: str) -> str:
    """What the writing model must say about where these numbers came from."""
    looked_up, total = _episuite_counts(run_dir)
    if looked_up == 0:
        return ("EPI Suite 자체가 아니라 대체 추정이라는 점과 벤치마크 오차를 "
                "반드시 함께 쓸 것.")
    if looked_up == total:
        return ("모든 행이 EPI Suite v4.11 MPBPWIN 직접 조회값이라는 점을 쓸 것.")
    return (f"위 표 {total}행 가운데 {looked_up}행만 EPI Suite v4.11 MPBPWIN "
            "직접 조회값이고 나머지는 대체 추정이라는 점을, 출처 열을 가리키며 "
            "반드시 쓸 것. 조회값과 대체 추정은 각각 다른 문장에서 다룬다. "
            "대체 추정 쪽에는 벤치마크 오차를 함께 쓸 것.")


def _episuite_surrogate_gap(run_dir: str) -> list[str]:
    """How far the surrogate was off on the species that were looked up.

    With several species looked up this is a real check on the group-
    contribution method, so the span is quoted rather than every species: the
    per-species numbers stay in estimates.json.  The span is read from the
    file, not recomputed, so check_numbers.py can verify it.
    """
    path = os.path.join(run_dir, "episuite", "estimates.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        gap = json.load(fh).get("surrogate_gap_vs_lookup")
    if not gap:
        return []
    n = gap["n_species"]
    bits = []
    if gap.get("bp_min_c") is not None:
        bits.append(f"끓는점 {gap['bp_min_c']:g}~{gap['bp_max_c']:g}°C")
    if gap.get("mp_min_c") is not None:
        bits.append(f"녹는점 {gap['mp_min_c']:g}~{gap['mp_max_c']:g}°C")
    tail = ("분자가 클수록 벌어진다. 이 보고서가 대체 추정을 조회값과 같은 자격으로 "
            "쓰지 않는 근거다." if n > 1 else
            "한 종의 결과이므로 평균 오차로 읽지 않는다.")
    return [f" 이 {n}종에서 대체 추정이 조회값과 벌어진 폭은 "
            + ", ".join(bits) + f"였다. {tail} 종별 값은 `estimates.json`에 있다."]


def _episuite_source_legend(run_dir: str) -> list[str]:
    """A legend under the table naming each value of the 출처 column."""
    looked_up, total = _episuite_counts(run_dir)
    if total == 0:
        return []
    out = [""]
    if looked_up:
        # One paragraph, not three: this legend sits inside a 20-page ceiling.
        out.append(f"출처 열의 'EPI Suite 조회'는 EPI Suite v4.11 MPBPWIN 직접 "
                   "조회값({looked_up}/{total}행), '대체 추정'은 Joback 기여도법"
                   "(끓는점)과 Stein-Brown 보정(녹는점)의 값이다."
                   .format(looked_up=looked_up, total=total)
                   + ("" if looked_up == total else
                      " 조회하지 못한 화학종은 대체 추정을 그대로 두었다.")
                   + "".join(_episuite_surrogate_gap(run_dir)))
    else:
        out.append("출처 열이 모두 '대체 추정'이다. EPI Suite를 직접 조회한 값은 "
                   "아직 없고, Joback 기여도법(끓는점)과 Stein-Brown 보정(녹는점)의 "
                   "추정값이다.")
    out.append("")
    return out


def _mopac_validation_table() -> list[str]:
    """The PM6 runs that did execute, as the method-validation panel.

    Section 8.2 usually has to report that MOPAC did not run on the target's
    structures.  That alone says nothing about whether the method works, so the
    panel of real PM6 runs bundled with the skill goes in first: it shows what
    the PKA keyword returns on an O-H site, and what it returns on an N-H one.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "references", "mopac_validation.json")
    path = os.path.normpath(path)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        v = json.load(fh)
    out = [f"**방법 검증 — 실제로 실행한 {v['program']} 계산**", "",
           f"키워드: `{v['keywords']}` · 실행: {v['run_on']} · "
           f"원본 출력: `{v['raw_outputs']}`", ""]
    out += ["| 분자 | 자리 | pKa | 결과 종류 | 방법 |",
            "|---|---|---|---|---|"]
    for r in v["runs"]:
        out.append(f"| {r['molecule']} | {r['site']} | {r['pka']} | "
                   f"{r['result_type']} | {r['method']} |")
    out += ["", f"판정 규칙: {v['rule']}", ""]
    return out


def _species_count_hint(run_dir: str) -> str:
    """Tell the writer how many species each step's table row set holds.

    The 6th run wrote "두 화학종" where the table lists three, and a Korean
    numeral carries no digit for `check_numbers.py` to verify.  The counts go
    into the hint so the sentence can be written from the table rather than
    from memory of it.
    """
    path = os.path.join(run_dir, "episuite", "estimates.csv")
    if not os.path.exists(path):
        return ""
    counts: dict[str, int] = {}
    solid: dict[str, int] = {}
    liquid: dict[str, int] = {}
    above_bp: dict[str, int] = {}
    try:
        with open(path, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if str(row.get("route", "")).strip() != "1":
                    continue
                step = str(row.get("step", "")).strip()
                counts[step] = counts.get(step, 0) + 1
                try:
                    temp = float(row["step_temperature_c"])
                    mp = float(row["mp_c"])
                    bp = float(row["bp_c"])
                except (KeyError, TypeError, ValueError):
                    continue
                if temp < mp:
                    solid[step] = solid.get(step, 0) + 1
                elif temp >= bp:
                    above_bp[step] = above_bp.get(step, 0) + 1
                else:
                    liquid[step] = liquid.get(step, 0) + 1
    except OSError:
        return ""
    if not counts:
        return ""
    parts = []
    for step in sorted(counts):
        n = counts[step]
        state = []
        if solid.get(step):
            state.append(
                "전부 고체" if solid[step] == n else f"{solid[step]}종 고체"
            )
        if liquid.get(step):
            state.append(
                "전부 액체" if liquid[step] == n else f"{liquid[step]}종 액체"
            )
        if above_bp.get(step):
            state.append(
                "전부 끓는점 위" if above_bp[step] == n
                else f"{above_bp[step]}종 끓는점 위"
            )
        suffix = f"({', '.join(state)})" if state else ""
        parts.append(f"단계 {step} {n}종{suffix}")
    listed = ", ".join(parts)
    # A Korean numeral carries no digit, so a writing model can get the count
    # wrong without any check seeing it.  The phrase is handed over finished.
    numerals = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯"}
    # "단계 2은"/"단계 2는" is one more particle to get wrong, so the list
    # avoids the particle entirely.
    spelled = ", ".join(
        f"단계 {step} 「{numerals[counts[step]]} 화학종」"
        for step in sorted(counts) if counts[step] in numerals)
    spelled_text = f" 한글로 셀 때 쓰는 말은 {spelled}." if spelled else ""
    return (
        f" 표의 단계별 화학종 수와 상태는 {listed}이고, 수를 세거나"
        " 상태를 말할 때 이 값을 쓴다. 괄호 안이 반응 온도에서의 상태이며,"
        f" 반응 온도가 녹는점보다 낮은 것이 고체다.{spelled_text}"
    )


def _mopac_hint(run_dir: str) -> str:
    """What section 8.2's writer is asked for, depending on what MOPAC did.

    Writing "MOPAC이 실행되지 않았다면 ..." into the hint made the writing model
    reason about a case that did not happen; the branch belongs here, where the
    output files say which case it is.
    """
    path = os.path.join(run_dir, "mopac", "summary.json")
    done = 0
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                done = len([r for r in json.load(fh).get("rows", []) if r.get("ok")])
        except (OSError, json.JSONDecodeError):
            done = 0
    if done:
        return ("생성열과 HOMO·LUMO 간격에서 읽을 수 있는 것을 쓰고, 그림의 간격이 "
                "가장 좁은 구조가 왜 그런지 한 문장. 값은 단일 구조 PM6 계산이고 "
                "용매 효과가 들어 있지 않다는 한계도 함께. 한 문단.")
    return ("이 실행에서는 입력 `.mop`만 만들어졌다는 사실과 그 뜻을 한 문단. "
            "수치 자리는 비워 둔 채로 해설한다.")


def _mopac_provenance(run_dir: str) -> list[str]:
    """Where the section 8.2 numbers came from, and on which build.

    The version is read out of MOPAC's own output by the runner, so the line
    cannot drift from the numbers in the table above it.
    """
    path = os.path.join(run_dir, "mopac", "summary.json")
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as fh:
            summary = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return []
    rows = summary.get("rows", [])
    done = [r for r in rows if r.get("ok")]
    if not done:
        return []
    version = summary.get("mopac_version")
    version_text = f"MOPAC v{version}" if isinstance(version, str) else "MOPAC"
    return [
        f"위 {len(done)}종은 이 보고서를 만든 실행에서 {version_text}로 직접 계산했다. "
        f"키워드는 `{summary.get('keywords', '')}`이고, 입력 구조는 RDKit "
        "ETKDGv3(고정 시드) + MMFF 최적화 결과다. 원본 `.mop`·`.out`·`.arc`는 "
        "실행 결과물의 `mopac/`에 그대로 두었다.",
        "",
    ]


def _benchmark_table(models_dir: str | None) -> list[str]:
    """Performance numbers straight from the files the training runs wrote.

    These are the numbers the brief is strictest about: each one has to carry
    its dataset and split, and two of them come from different datasets and
    must never be read as a ranking.  So the table is generated, not left to
    the writing model to transcribe.
    """
    rows = [("모델", "자료", "split", "R²", "RMSE", "MAE")]
    found = False
    if models_dir:
        drfp = os.path.join(models_dir, "drfp_bh_metrics.json")
        bert = os.path.join(models_dir, "rxn_yields_validation.json")
        if os.path.exists(drfp):
            d = json.load(open(drfp, encoding="utf-8"))
            rows.append(("DRFP + XGBoost", d.get("dataset", "?"),
                         f"{d.get('sheet')} held-out {d.get('n_test')}건",
                         f"{d.get('r2')}", f"{d.get('rmse')} %", f"{d.get('mae')} %"))
            found = True
        if os.path.exists(bert):
            d = json.load(open(bert, encoding="utf-8"))
            rows.append(("Yield-BERT (rxn_yields)", "Buchwald-Hartwig HTE (Dreher & Doyle)",
                         f"{d.get('sheet')} held-out {d.get('n_test')}건 (동일 split)",
                         f"{d.get('r2')}", f"{d.get('rmse')} %", f"{d.get('mae')} %"))
            found = True
    # The course's own figure, kept as the contrast case.
    rows.append(("DRFP + RandomForest", "AstraZeneca ELN 실험 기록", "held-out",
                 "0.2315", "—", "20.80 % (기준선 26.36 %)"))

    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    out.append("")
    out.append("위 표의 마지막 줄은 **다른 자료**에서 나온 값이다. 앞의 줄들과 나란히 놓고 "
               "모델의 우열을 말할 수 없다. HTE 평판 자료는 성분 격자가 고르고 측정이 "
               "한 실험실에서 나와 쉽고, ELN 기록은 조건이 제각각이라 어렵다.")
    if not found:
        out.append("")
        out.append("> 학습 결과 파일을 찾지 못해 이번 실행의 측정값을 싣지 못했다. "
                   "`models/` 경로를 `--models`로 지정하고 다시 생성할 것.")
    return out


WIDTH_DELTA = 0          # percentage points added to every figure width
WIDTH_FLOOR = 40         # below this the atom labels in a scheme go to mush


def _write(lines: list[str], out_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    text = "\n".join(lines) + "\n"
    if WIDTH_DELTA:
        text = re.sub(
            r"width=(\d+)%",
            lambda m: "width=%d%%" % max(WIDTH_FLOOR,
                                         min(100, int(m.group(1)) + WIDTH_DELTA)),
            text)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--figures", help="figures.py manifest (figures.json)")
    ap.add_argument("--models", help="directory holding the trained yield models")
    ap.add_argument("--width-delta", type=int, default=0,
                    help="그림 폭을 한꺼번에 N %%p 옮긴다 (쪽수가 20을 넘으면 -6). "
                         f"{WIDTH_FLOOR} %% 아래로는 내려가지 않는다")
    ap.add_argument("--writer", default="초안 (Claude) — Solar Pro 4 재생성 전",
                    help="문장을 쓴 모델 이름. 표지에 그대로 적힌다")
    args = ap.parse_args()
    global WIDTH_DELTA
    WIDTH_DELTA = args.width_delta
    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    figures = None
    if args.figures and os.path.exists(args.figures):
        with open(args.figures, encoding="utf-8") as fh:
            figures = json.load(fh)
    elif args.figures:
        print(f"WARNING: {args.figures} not found; the report will have no evidence figures",
              file=sys.stderr)
    models_dir = args.models
    if models_dir is None:
        guess = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                              "..", "..", "..", "models"))
        models_dir = guess if os.path.isdir(guess) else None
    run_dir = os.path.dirname(os.path.abspath(args.results))
    path = render(results, args.out, run_dir, figures, models_dir, args.writer)
    text = open(path, encoding="utf-8").read()
    n_slots = len(re.findall(r"^> \*\*\[WRITE \d+\]\*\*", text, re.M))
    # Fingerprint of the scaffold as generated.  check_generated.py compares the
    # scaffold against this before it compares the report against the scaffold:
    # a writing model that edits the scaffold itself (Solar 7th run rewrote a
    # MOPAC table cell there to match its report) would otherwise pass unseen.
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    with open(path + ".sha256", "w", encoding="utf-8") as fh:
        fh.write(digest + "\n")
    print(f"wrote {path} with {n_slots} prose slots to fill")
    print(f"wrote {path}.sha256 (뼈대가 그 뒤로 바뀌었는지 확인하는 지문)")
    if WIDTH_DELTA:
        print(f"그림 폭을 모두 {WIDTH_DELTA:+d} %p 옮겼다 (최소 {WIDTH_FLOOR} %)")


if __name__ == "__main__":
    main()
