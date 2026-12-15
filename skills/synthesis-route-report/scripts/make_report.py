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
import json
import os
import sys
from typing import Any

SLOT = "<!-- WRITE: {hint} -->"


def slot(hint: str) -> str:
    return (f"{SLOT.format(hint=hint)}\n"
            f"> **[작성 필요]** {hint}\n")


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
           writer: str = "Solar Pro 4") -> str:
    base = os.path.dirname(os.path.abspath(out_path))
    t = results["target"]
    L: list[str] = []
    a = L.append
    fig = [0]
    figures = figures or {}
    WIDTHS = {
        "engine_status": "100%",
        "yield_vs_literature": "75%",
        "applicability": "80%",
        "temperature_vs_phase": "85%",
        "model_benchmarks": "72%",
        "parity": "85%",
    }

    def figure(path: str, caption: str, width: str = "85%") -> None:
        fig[0] += 1
        alt = caption.split(".")[0].strip()
        if len(alt) > 70:
            alt = alt[:67] + "..."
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
        figure(item["path"], item.get("caption", key), width=WIDTHS.get(key, "85%"))
        return True

    a(f"# {results['name']} 합성 경로 예측 보고서")
    a("")
    a(f"- **대상 물질**: {results['name']} ({t.get('formula', '')})")
    a(f"- **SMILES**: `{t.get('smiles', t['input_smiles'])}`")
    a(f"- **InChIKey**: `{t.get('inchikey', '')}`")
    a(f"- **실행 일시**: {results['generated_at']}")
    a(f"- **실행 환경**: Python {results['environment']['python']}, "
      f"{results['environment']['platform']}")
    a(f"- **문장 작성**: {writer} — `synthesis-route-report` 스킬")
    a("- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)")
    a("")

    # ---------------------------------------------------------------- 1
    a("## 1. 물질 선정 이유")
    a("")
    a(slot("이 분자가 무엇이고 어떤 적응증·표적을 갖는지 한 문단."))
    if results["routes"]:
        figure(results["routes"][0]["figures"]["structures"]["target"],
               f"{results['name']}의 구조", width="55%")
    a(slot("구조적 특징 한 문단. 어떤 골격이고 어떤 작용기가 있는지."))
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
    for e in results["engines"]:
        status = "**사용함**" if e["available"] else f"미사용 — {e['detail']}"
        a(f"| {e['name']} | {e['role']} | {status} | {e['github']} |")
    a("")
    used = [e["name"] for e in results["engines"] if e["available"]]
    unused = [e["name"] for e in results["engines"] if not e["available"]]
    a(f"이번 실행에서 실제로 동작한 모델은 {', '.join(used) if used else '없음'}이다. "
      f"{', '.join(unused)}은(는) 위 표의 사유로 실행되지 않았다."
      if unused else
      f"이번 실행에서는 {', '.join(used)}이(가) 모두 동작했다.")
    a("")
    s = results["search"]
    a(f"경로 탐색 엔진: `{s['engine']}` (템플릿 {s['n_templates']}종, "
      f"재고 모형 `{s['stock_model']}`, 최대 깊이 {s['max_depth']}, "
      f"확장 {s['expansions']}회).")
    a("")
    a(slot("돌지 않은 모델이 보고서에 미친 영향을 한 문단으로. "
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
    for route in results["routes"]:
        a(f"### 3.{route['rank']} 경로 {route['rank']} — {route['n_steps']}단계")
        a("")
        a(slot(f"경로 {route['rank']}의 전략을 한 문단으로. "
               "몇 단계이고 어떤 순서로 골격을 세우는지."))
        if route["figures"].get("tree"):
            figure(route["figures"]["tree"],
                   f"경로 {route['rank']}의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 "
                   "화살표 옆에 반응·조건·예상 수율을 적었다")
        a(f"**출발물질 {len(route['starting_materials'])}종**: "
          + ", ".join(f"`{x}`" for x in route["starting_materials"]))
        a("")
        if route["rank"] == 1 and route["figures"]["structures"].get("starting_materials"):
            figure(route["figures"]["structures"]["starting_materials"],
                   f"경로 {route['rank']}의 출발물질", width="70%")
        a("| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |")
        a("|---|---|---|---|")
        for st in route["steps"]:
            a(f"| {st['index']} | {st['template_name']} | `{st['rxn_class']}` "
              f"| {st['template_reliability']} |")
        a("")
        a("각 단계의 반응 SMILES는 부록 C에 있다.")
        a("")
        for i, st in enumerate(route["steps"]):
            a(f"#### 단계 {st['index']}: {st['template_name']}")
            a("")
            if route["rank"] == 1:
                figure(route["figures"]["steps"][i]["path"],
                       f"경로 {route['rank']} 단계 {st['index']}. {st['template_name']}",
                       width="80%")
            else:
                a(f"반응식 이미지: `{_rel(route['figures']['steps'][i]['path'], base)}` "
                  "(지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)")
                a("")
            a(f"- 화학적 근거: {st['note']}")
            a(f"- 문헌: {st['refs']}")
            a("")
            a(slot(f"단계 {st['index']}을 한 문단으로 설명. "
                   "무엇이 무엇을 공격해 어떤 결합이 생기는지."))
            a("")
    if len(results["routes"]) > 1:
        a("### 3.N 경로 비교")
        a("")
        a("| 경로 | 단계 수 | 평균 템플릿 신뢰도 | 전체 예상 수율 | 출발물질 수 |")
        a("|---|---|---|---|---|")
        for r in results["routes"]:
            a(f"| {r['rank']} | {r['n_steps']} | {r['mean_template_reliability']} "
              f"| {r['yields']['overall_percent']} % | {len(r['starting_materials'])} |")
        a("")
        a(slot("어느 경로를 추천하는지와 그 이유. 단계 수, 전체 수율, "
               "출발물질 접근성, 공정 위험을 근거로 쓸 것."))
        a("")

    # ---------------------------------------------------------------- 4
    a("## 4. 합성 조건")
    a("")
    for route in results["routes"]:
        a(f"### 4.{route['rank']} 경로 {route['rank']}의 조건")
        a("")
        for i, st in enumerate(route["steps"]):
            cond = route["conditions"][i]
            a(f"**단계 {st['index']} — {st['template_name']}** "
              f"(출처: {cond['source']})")
            a("")
            a("| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |")
            a("|---|---|---|---|---|---|---|---|")
            for j, c in enumerate(cond["conditions"], 1):
                a(f"| {j} | {c['reagent']} | {c['catalyst']} | {c['base']} | {c['solvent']} "
                  f"| {c['temperature_c']} | {c['time_h']} | {c['atmosphere']} |")
            a("")
            for c in cond["conditions"]:
                if c.get("rationale"):
                    a(f"- 선택 근거: {c['rationale']}")
            for n in cond["notes"]:
                a(f"- 주의: {n}")
            for al in cond["alerts"]:
                a(f"- 기질 경고: {al}")
            a("")
    a(slot("조건 전반에 대한 해석 한 문단. 기질 경고가 조건 선택을 어떻게 "
           "제약하는지 구체적으로."))
    a("")
    a("> ASKCOS·Parrot을 실행했다면 그 결과를 위 표와 **나란히** 싣고, "
      "내장 지식베이스와 다른 부분을 명시한다. 한쪽으로 합치지 않는다. "
      "ASKCOS의 온도는 켈빈이므로 섭씨로 변환하고 원본 값을 괄호로 남긴다.")
    a("")

    # ---------------------------------------------------------------- 5
    a("## 5. 산출율")
    a("")
    for route in results["routes"]:
        a(f"### 5.{route['rank']} 경로 {route['rank']}")
        a("")
        a("| 단계 | 반응 | 예상 수율 | 출처 |")
        a("|---|---|---|---|")
        any_missing = False
        for i, st in enumerate(route["steps"]):
            value, source = _fmt_yield(route["yields"]["per_step"][i])
            if value == "예측하지 못함":
                any_missing = True
            a(f"| {st['index']} | {st['template_name']} | {value} | {source} |")
        a("")
        if any_missing:
            a("일부 단계가 적용범위 밖이라 모델 예측값이 없다. 아래 5.x의 판정을 참고한다.")
        a(f"단계별 값을 곱한 전체 예상 수율은 **{route['yields']['overall_percent']} %**다. "
          f"{route['yields']['comment']}")
        a("")
        if route["rank"] == 1:
            evidence_figure("yield_vs_literature")
            a(slot("예측 수율과 문헌 수율이 어긋나는 단계를 짚고 그 이유를 쓸 것. "
                   "이탈기나 촉매가 문헌과 다른 단계는 수치를 직접 비교하면 안 된다는 점도 함께."))
            a("")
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
        if route["rank"] == 1:
            evidence_figure("applicability")
        a(slot("적용범위 판정 결과를 한 문단으로 해설. "
               "반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것."))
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
           "두 자료를 나란히 놓고 모델의 우열을 말하면 안 된다는 점을 분명히 할 것."))
    a("")
    a("### 6.2 실패 사례")
    a("")
    a(slot("docs/failures.md 의 항목을 정리. 무엇이 / 어느 단계에서 / 원문 오류 / "
           "보고서에서 빠진 내용 / 대안 순으로."))
    a("")
    a("### 6.3 구조적 한계")
    a("")
    a(slot("최소한 다음을 다룰 것: 템플릿 기반 탐색의 범위 한계, "
           "재고 모형이 실제 카탈로그가 아니라는 점, 수율 모델의 좁은 적용범위, "
           "위치·입체선택성과 보호기 전략을 아무 모델도 검사하지 않는다는 점, "
           "조건 추천이 기질 특이적이지 않고 반응 종류 수준이라는 점."))
    a("")

    # ---------------------------------------------------------------- 7
    a("## 7. 결론")
    a("")
    a(slot("추천 경로와 이유."))
    a(slot("실험자가 먼저 확인해야 할 것."))
    a(slot("모델 출력 중 그대로 믿어도 되는 부분과 문헌 확인이 필요한 부분."))
    a("")

    # ---------------------------------------------------------------- 8
    a("## 8. 추가 분석")
    a("")
    for title, hint, artefact in [
        ("8.1 EPI Suite 끓는점·녹는점과 반응 온도",
         "위 표를 해설. 각 단계 온도에서 물질이 액체인지 고체인지, 날아갈 위험이 있는지. "
         "EPI Suite 자체가 아니라 대체 추정이라는 점과 벤치마크 오차를 반드시 함께 쓸 것. "
         "표에 없는 값을 새로 쓰지 말 것.",
         os.path.join(run_dir, "episuite", "estimates.csv")),
        ("8.2 MOPAC 양자 계산",
         "위 표를 해설. pKa 판정 열의 뜻을 설명할 것: O–H 자리만 PM6로 계산하고 "
         "N–H는 '계산 불가', 둘 다 없으면 '해당 없음'이다. MOPAC이 실행되지 않았다면 "
         "입력만 만들어졌다는 사실을 분명히 쓰고 수치를 지어내지 말 것.",
         os.path.join(run_dir, "mopac", "summary.csv")),
        ("8.3 3차원 구조와 반응물 접근성",
         "위 표를 해설. 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이고 "
         "0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 단일 입체배좌 "
         "하나만 본 결과라는 한계를 함께 쓸 것.",
         os.path.join(run_dir, "geometry", "accessibility.csv")),
        ("8.4 하네스별 결과물 비교",
         "docs/harness-comparison.md 의 내용을 표로 정리하고 차이의 원인을 해설.",
         None),
    ]:
        a(f"### {title}")
        a("")
        if title.startswith("8.1"):
            evidence_figure("temperature_vs_phase")
            for line in _csv_table(
                os.path.join(run_dir, "episuite", "estimates.csv"),
                [("step", "단계"), ("smiles", "화학종"), ("mw", "MW"),
                 ("mp_c", "추정 녹는점 (°C)"), ("bp_c", "추정 끓는점 (°C)"),
                 ("step_temperature_c", "반응온도 (°C)"),
                 ("group_coverage", "기여도 적용률")], route="1"):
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
        elif title.startswith("8.3"):
            for line in _csv_table(
                os.path.join(run_dir, "geometry", "accessibility.csv"),
                [("step", "단계"), ("role", "역할"), ("element", "원자"),
                 ("neighbours_within_5A", "5 Å 내 이웃"),
                 ("sasa_A2", "SASA (Å²)"), ("reference_sasa_A2", "기준 SASA (Å²)"),
                 ("relative_accessibility", "상대 노출도")], route="1"):
                a(line)
        if artefact and os.path.exists(artefact):
            a(f"원자료: `{_rel(artefact, base)}`")
            a("")
        elif artefact:
            a(f"> 이 분석은 실행되지 않았다. `{_rel(artefact, base)}` 가 없다. "
              "실행하지 않았다면 그 사실을 쓰고 추정값으로 채우지 않는다.")
            a("")
        a(slot(hint))
        a("")

    a("## 부록 A. 실행 명령")
    a("")
    a("```bash")
    a(f"python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \\")
    a(f"  --smiles \"{t.get('smiles', t['input_smiles'])}\" \\")
    a(f"  --name \"{results['name']}\" --out {run_dir}")
    a("```")
    a("")
    a(f"전체 실행 시간: {results['runtime_seconds']} 초")
    a("")
    a("## 부록 C. 단계별 반응 SMILES")
    a("")
    for route in results["routes"]:
        a(f"경로 {route['rank']}:")
        a("")
        for st in route["steps"]:
            a(f"{st['index']}. `{st['reaction_smiles']}`")
        a("")

    a("## 부록 B. 참고 문헌")
    a("")
    seen: set[str] = set()
    for route in results["routes"]:
        for st in route["steps"]:
            if st["refs"] not in seen:
                seen.add(st["refs"])
                a(f"- {st['refs']}")
    for e in results["engines"]:
        a(f"- {e['name']}: {e['github']}")
    a("")

    _write(L, out_path)
    return out_path


def _csv_table(path: str, columns: list[tuple[str, str]],
               route: str | None = None) -> list[str]:
    """Render selected columns of an extras CSV as a Markdown table.

    These tables hold measured or estimated values, so they are generated here
    rather than left to the writing model to copy -- a transcribed table is a
    table with a typo in it.  Only the interpretation is left as prose.
    """
    if not os.path.exists(path):
        return [f"> 이 분석의 원자료 `{os.path.basename(path)}`가 없다. "
                "실행하지 않았다면 그 사실을 쓰고 추정값으로 채우지 않는다.", ""]
    rows: list[list[str]] = []
    with open(path, encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            if route is not None and rec.get("route") not in (None, route):
                continue
            rows.append([(rec.get(key) or "—").strip() or "—" for key, _ in columns])
    if not rows:
        return [f"> `{os.path.basename(path)}`에 해당하는 행이 없다.", ""]
    head = [label for _, label in columns]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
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


def _write(lines: list[str], out_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--figures", help="figures.py manifest (figures.json)")
    ap.add_argument("--models", help="directory holding the trained yield models")
    ap.add_argument("--writer", default="Solar Pro 4",
                    help="문장을 쓴 모델 이름. 표지에 그대로 적힌다")
    args = ap.parse_args()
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
    n_slots = open(path, encoding="utf-8").read().count("<!-- WRITE:")
    print(f"wrote {path} with {n_slots} prose slots to fill")


if __name__ == "__main__":
    main()
