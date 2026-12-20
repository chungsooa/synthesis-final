#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that every number in the report can be traced to a result file.

The brief is strict about two things, and both are checkable mechanically:

1. **Every number has a source.**  A percentage, a temperature or an equivalent
   that appears in the report but in none of the run's artefacts is either a
   transcription slip or something the writing model made up.  Either way it
   has to go.
2. **Every performance figure carries its dataset.**  This project holds an
   R-squared of 0.95 and an R-squared of 0.23 that come from different
   datasets.  A sentence that gives one of them without naming the dataset and
   the split invites exactly the misreading the brief warns about.

The checker is deliberately noisy in one direction only: it reports numbers it
cannot account for, and never rewrites anything.  Clearing a finding is a
judgement call -- some numbers legitimately come from a cited paper rather than
from a run -- so it prints the line and lets a person decide.

Usage:

    python3 check_numbers.py --report report/x-보고서.md --results runs/x/results.json

Exit status is 1 when anything is unaccounted for, so it can gate a build.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys

# A number in prose: 1,187 / 0.9492 / 6.2 / 85 / 493.62
# The trailing guard rejects only more digits, not any word character: Korean
# text runs straight into its numbers ("33,521자"), and \w matches Hangul, so a
# \w guard would make the regex backtrack and read "33" instead of "33,521".
NUM_RE = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![0-9.])")

# Lines that are structure, not claims.
SKIP_LINE_RE = re.compile(r"^\s*(#{1,6}\s|!\[|\[|>|```|\|?\s*-{3,})")

# The header's stamped lines carry a clock time, and a minute such as 02:49
# is a number no evidence file can hold.  `stamp_writer.py` writes them, so
# they are provenance about the run rather than a claim inside it.
STAMPED_HEADER_RE = re.compile(
    r"^\s*-\s*\*\*(문장 작성|파이프라인 실행 일시|실행 일시|보고서 생성 환경"
    r"|도구 실행 환경)\*\*")

# The generator's own prose slots: instructions to the writing model, not
# claims in the finished report.
SLOT_RE = re.compile(r"<!--\s*WRITE:|\*\*\[WRITE\s*\d+\]\*\*|\*\*\[작성 필요\]\*\*")

# Inline code spans.
CODE_SPAN_RE = re.compile(r"`[^`]*`")

# Markers that a line is making a performance claim.
METRIC_RE = re.compile(r"R²|R\^?2\b|RMSE|MAE|정확도|결정계수")

# Words that count as naming the dataset a metric came from.
DATASET_WORDS = [
    "HTE", "Buchwald", "Dreher", "Doyle", "FullCV", "held-out", "holdout",
    "ELN", "AstraZeneca", "AZ ", "USPTO", "학습 자료", "자료", "split", "데이터셋",
]

# Numbers that are never claims about chemistry or performance.
STRUCTURAL_CONTEXT = re.compile(
    r"(그림|표|장|절|부록|쪽|페이지|단계\s*\d|경로\s*\d|^\s*\d+\.)")


def _norm(x) -> str | None:
    """A number as a comparable string, so 85, 85.0 and '85' all match."""
    if x is None:
        return None
    try:
        v = float(str(x).replace(",", "").replace("%", "").strip())
    except (TypeError, ValueError):
        return None
    return f"{v:.6g}"


def _walk(obj, out: set[str]) -> None:
    """Every number anywhere in a JSON artefact counts as sourced."""
    if isinstance(obj, dict):
        for v in obj.values():
            _walk(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _walk(v, out)
    elif isinstance(obj, bool):
        return
    elif isinstance(obj, (int, float)):
        n = _norm(obj)
        if n:
            out.add(n)
    elif isinstance(obj, str):
        for m in NUM_RE.finditer(obj):
            n = _norm(m.group(1))
            if n:
                out.add(n)


def collect_known(paths: list[str]) -> tuple[set[str], list[str]]:
    """Numbers from the run's artefacts, plus the files they came from."""
    known: set[str] = set()
    used: list[str] = []
    for path in paths:
        if not os.path.exists(path):
            continue
        used.append(path)
        if path.endswith(".json"):
            try:
                with open(path, encoding="utf-8") as fh:
                    _walk(json.load(fh), known)
            except (OSError, json.JSONDecodeError) as exc:
                print(f"  (읽지 못함: {path} — {exc})", file=sys.stderr)
        else:
            try:
                with open(path, encoding="utf-8", newline="") as fh:
                    for row in csv.reader(fh):
                        for cell in row:
                            _walk(cell, known)
            except OSError as exc:
                print(f"  (읽지 못함: {path} — {exc})", file=sys.stderr)
    return known, used


def artefact_paths(results: str, models: str | None, extra: list[str]) -> list[str]:
    run_dir = os.path.dirname(os.path.abspath(results))
    paths = [results]
    for sub in ("episuite", "mopac", "geometry", "figures", "mapping"):
        paths += sorted(glob.glob(os.path.join(run_dir, sub, "*.json")))
        paths += sorted(glob.glob(os.path.join(run_dir, sub, "*.csv")))
    if models:
        paths += sorted(glob.glob(os.path.join(models, "*.json")))
    ref_dir = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            "..", "references"))
    paths += sorted(glob.glob(os.path.join(ref_dir, "*.json")))
    # Measurements recorded by hand but still auditable: the determinism check,
    # harness runs, anything else the repository documents as a number.
    repo_docs = os.path.normpath(os.path.join(ref_dir, "..", "..", "..", "docs"))
    paths += sorted(glob.glob(os.path.join(repo_docs, "*.json")))
    paths += extra
    return paths


def check(report: str, known: set[str]) -> tuple[list[str], list[str]]:
    unsourced: list[str] = []
    undocumented_metrics: list[str] = []
    in_fence = False

    lines = open(report, encoding="utf-8").read().split("\n")
    # The dataset that qualifies a metric often sits a line away, because Korean
    # prose wraps mid-sentence.  So the metric rule reads the whole paragraph.
    paragraphs = _paragraph_of_line(lines)

    with open(report, encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not line.strip() or SLOT_RE.search(line):
                continue

            para = paragraphs.get(lineno, line)
            if METRIC_RE.search(line) and not any(w in para for w in DATASET_WORDS):
                undocumented_metrics.append(f"{lineno}: {line.strip()}")

            if SKIP_LINE_RE.match(line) or STAMPED_HEADER_RE.match(line):
                continue
            # `...` spans hold paths, commands and copied error text.  The
            # numbers in them are quotations, not claims about chemistry.
            line = CODE_SPAN_RE.sub(lambda m: " " * len(m.group(0)), line)

            for m in NUM_RE.finditer(line):
                token = m.group(1)
                n = _norm(token)
                if n is None or n in known:
                    continue
                # Small whole numbers are almost always counts, ordinals or
                # section references, and flagging them drowns the real finds.
                try:
                    if float(n) < 10 and float(n) == int(float(n)):
                        continue
                except ValueError:
                    continue
                window = line[max(0, m.start() - 14): m.end() + 8]
                if STRUCTURAL_CONTEXT.search(window):
                    continue
                unsourced.append(f"{lineno}: …{window.strip()}…  (값 {token})")

    return unsourced, undocumented_metrics


def _paragraph_of_line(lines: list[str]) -> dict[int, str]:
    """Map each 1-based line number to the blank-line-delimited block it sits in."""
    out: dict[int, str] = {}
    start = 0
    for i, line in enumerate(lines):
        if line.strip():
            continue
        block = "\n".join(lines[start:i])
        for n in range(start + 1, i + 1):
            out[n] = block
        start = i + 1
    block = "\n".join(lines[start:])
    for n in range(start + 1, len(lines) + 1):
        out[n] = block
    return out


# Endings that only make sense as an order to the writing model.  A sentence
# ending this way in the finished report is an instruction that leaked into the
# body: the report would be telling its reader what to write.
# Phrases that are about the writing task, never about chemistry.  The 4th
# Solar run ended section 8.5 with "표의 숫자를 다시 적지 않으며, 두 문단 이내로
# 적음." -- the hint's own words, restyled into 명사형 so no suffix match could
# catch them.  These are matched anywhere in the body, not only in blockquotes.
# Deliberately narrow: "자리 표시" and "지어내지" are things the report itself
# legitimately says about its own failures, so they are not listed here.
_META_PHRASES = (
    "표의 숫자를 다시 적", "문단 이내", "한 문단으로", "두 문단으로",
    "본문 문장으로", "작성 모델에게", "힌트대로", "줄을 남기지",
    # 5th run: the hint's prohibition restyled into 명사형 at the end of 8.5.
    "쓰지 않음", "적지 않음", "지어내지 않음", "새로 쓰지", "순서대로만",
)

_WRITER_ORDERS = (
    "쓰지 말 것", "쓰지 않는다", "지어내지 말 것", "지어내지 않는다",
    "채우지 않는다", "채우지 말 것", "합치지 않는다", "남긴다", "명시한다",
    "적을 것", "쓸 것", "말 것", "변환하고", "작성 필요",
)


def check_draft_byline(path: str) -> None:
    """A notice, not a failure: the draft byline is correct for a draft.

    It is wrong only in the file that gets submitted, and this script cannot
    know which file that is -- so it says what it sees and leaves the call to
    the reader.
    """
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for line in lines:
        if line.startswith("- **문장 작성**:") and "초안" in line:
            print("알림: 머리말이 아직 '초안'이다. 제출본이라면 "
                  "stamp_writer.py로 작성 모델·하네스·시각을 찍을 것.")
            return


def generated_set(scaffold: str | None) -> set[str]:
    """Lines the scaffold itself wrote, which the instruction check must skip.

    The pipeline prints sentences like "…AiZynthFinder가 말한 것처럼 적지
    않는다", and a MOPAC table cell says "보고서 본문에 쓰지 않음".  Those are
    generated text, not the writing model quoting its brief.
    """
    if not scaffold or not os.path.exists(scaffold):
        return set()
    with open(scaffold, encoding="utf-8") as fh:
        return {ln.strip() for ln in fh if ln.strip()}


def check_instructions(report: str, generated: set[str] | None = None) -> list[str]:
    """Lines of the finished report that read as orders to the writing model.

    The scaffold marks each prose slot with one visible `> **[WRITE n]**`
    line.  Anything of that kind still present once the prose is filled in is a
    leak -- an unfilled slot, a slot the writing model appended to instead of
    replacing, or an instruction emitted as body text to begin with.  The older
    `<!-- WRITE: -->` / `[작성 필요]` shapes are matched too.
    """
    bad: list[str] = []
    for i, line in enumerate(open(report, encoding="utf-8"), 1):
        text = line.strip()
        if not text:
            continue
        # Both marker shapes: the current one-line "[WRITE n]" placeholder and
        # the older HTML comment, so a report produced by an earlier version of
        # the scaffold is still caught.  Any leftover HTML comment counts too:
        # the finished report has no reason to carry one, and an invisible
        # comment is exactly what slipped through before.
        if ("[WRITE" in text or "[작성 필요]" in text
                or "<!--" in text or "-->" in text):
            bad.append(f"{i}: {text[:90]}")
            continue
        # Only flag a standalone directive line, not prose that happens to end
        # this way mid-argument: a leaked hint sits alone as its own paragraph,
        # usually quoted.
        # Trailing punctuation and emphasis markers are stripped: a leaked
        # hint normally ends in a full stop, which defeats a bare endswith.
        stripped = text.lstrip("> ").rstrip("*_ .。!？?")
        if stripped.endswith(_WRITER_ORDERS) and text.startswith(">"):
            bad.append(f"{i}: {text[:90]}")
            continue
        if generated and text.strip() in generated:
            continue
        for phrase in _META_PHRASES:
            if phrase in text:
                bad.append(f"{i}: {text[:90]}  ← 작성 지시 문구 '{phrase}'")
                break
    return bad


_KO_NUMERALS = {"한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5, "여섯": 6,
                "일곱": 7, "여덟": 8, "아홉": 9, "열": 10}
_KO_ALT = "|".join(sorted(_KO_NUMERALS, key=len, reverse=True))

# "단계 2의 80.0 °C에서도 두 화학종의 녹는점보다" -- the step is named, so the
# count is checkable against the table that step's rows came from.
# A decimal point is part of a number ("80.0 °C"), so the window may cross it;
# a sentence-ending period is where the subject can change, so it may not.
_WITHIN = r"(?:[^.。\n]|\.(?=\d))"
_KO_SPECIES_RE = re.compile(
    rf"단계\s*(\d+){_WITHIN}{{0,60}}?({_KO_ALT})\s*(?:개의\s*)?화학종")
_KO_STEP_RE = re.compile(
    rf"경로\s*(\d+)\s*(?:은|는|이|가|의)?{_WITHIN}{{0,40}}?({_KO_ALT})\s*단계")


def _species_per_step(run_dir: str) -> dict[int, int]:
    """How many chemical species section 8.1's table lists for each step."""
    path = os.path.join(run_dir, "episuite", "estimates.csv")
    counts: dict[int, int] = {}
    if not os.path.exists(path):
        return counts
    try:
        with open(path, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                # Section 8.1 shows route 1 only.
                if str(row.get("route", "")).strip() != "1":
                    continue
                step = int(str(row.get("step", "")).strip())
                counts[step] = counts.get(step, 0) + 1
    except (OSError, ValueError):
        return {}
    return counts


def _steps_per_route(results_path: str) -> dict[int, int]:
    try:
        with open(results_path, encoding="utf-8") as fh:
            results = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    return {int(r["rank"]): len(r.get("steps", [])) for r in results.get("routes", [])}


def check_korean_counts(report: str, run_dir: str, results_path: str,
                        generated: set[str] | None = None) -> list[str]:
    """Korean numerals ("두 화학종") counted against the tables.

    `check()` only sees digits, so a sentence that says "두 화학종" where the
    table has three rows passes every other check in this file.  That happened
    in section 8.1 of the 6th run.  A numeral is only compared when the
    sentence names which step or route it is talking about; an unanchored
    numeral is left alone rather than guessed at.
    """
    species = _species_per_step(run_dir)
    steps = _steps_per_route(results_path)
    out: list[str] = []
    for i, line in enumerate(report.splitlines(), 1):
        if generated and line in generated:
            continue
        for m in _KO_SPECIES_RE.finditer(line):
            step, word = int(m.group(1)), m.group(2)
            want = species.get(step)
            if want is None or _KO_NUMERALS[word] == want:
                continue
            out.append(f"{i}: 단계 {step}의 화학종은 표에 {want}종인데 "
                       f"'{word} 화학종'이라고 썼다 — {line.strip()[:80]}")
        for m in _KO_STEP_RE.finditer(line):
            route, word = int(m.group(1)), m.group(2)
            want = steps.get(route)
            if want is None or _KO_NUMERALS[word] == want:
                continue
            # "에스터 아민화 한 단계와 방향족 친핵 치환 한 단계로 ... 2단계 경로임"
            # 처럼 줄 안에서 단계를 하나씩 세어 보이는 문장은, 같은 줄이 숫자로
            # 전체 단계 수를 바르게 밝히고 있으면 수가 맞는 것으로 본다.
            if re.search(rf"{want}\s*단계", line):
                continue
            out.append(f"{i}: 경로 {route}은 {want}단계인데 '{word} 단계'라고 썼다 "
                       f"— {line.strip()[:80]}")
    return out


# 조사 '(으)로'는 앞 음절의 받침으로 갈린다.  숫자를 읽었을 때 받침이 ㅇ·ㅁ·ㄱ인
# 0(영)·3(삼)·6(육)만 '으로'를 쓰고, 나머지는 받침이 없거나 ㄹ이라 '로'를 쓴다.
_EUIRO_OK = {"0", "3", "6"}
_PARTICLE_RE = re.compile(r"(\d)(?:\s*%)?\s*(으로)")


def check_particles(report: str, generated: set[str] | None = None) -> list[str]:
    """'0.971으로' -- the wrong form of the 로/으로 particle after a number."""
    out: list[str] = []
    for i, line in enumerate(report.splitlines(), 1):
        if generated and line in generated:
            continue
        for m in _PARTICLE_RE.finditer(line):
            if m.group(1) in _EUIRO_OK:
                continue
            out.append(f"{i}: 숫자 …{m.group(1)} 뒤에는 '로'를 쓴다 — "
                       f"{line.strip()[:80]}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", required=True, help="the report Markdown file")
    ap.add_argument("--results", required=True, help="the run's results.json")
    ap.add_argument("--models", help="directory holding the trained yield models")
    ap.add_argument("--scaffold",
                    help="뼈대 파일. 주면 생성된 줄은 지시문 검사에서 제외한다")
    ap.add_argument("--also", nargs="*", default=[],
                    help="further JSON or CSV files whose numbers count as sourced")
    args = ap.parse_args()

    models = args.models
    if models is None:
        guess = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                              "..", "..", "..", "models"))
        models = guess if os.path.isdir(guess) else None

    known, used = collect_known(artefact_paths(args.results, models, args.also))
    print(f"근거 파일 {len(used)}개에서 숫자 {len(known)}개를 읽었다.")
    for p in used:
        print(f"  - {p}")
    print()

    unsourced, metrics = check(args.report, known)
    generated = generated_set(args.scaffold)
    leaked = check_instructions(args.report, generated)
    with open(args.report, encoding="utf-8") as fh:
        report_text = fh.read()
    run_dir = os.path.dirname(os.path.abspath(args.results))
    miscounts = check_korean_counts(report_text, run_dir, args.results, generated)
    particles = check_particles(report_text, generated)
    check_draft_byline(args.report)

    if leaked:
        print(f"[지시문 유출] 작성 모델에게 주는 지시가 본문에 남은 줄 {len(leaked)}개:")
        for item in leaked:
            print(f"  {item}")
        print("  → 채우지 못한 WRITE 자리이거나, 지시문이 본문으로 출력되고 있다. "
              "make_report.py에서 그 줄을 빼거나 slot() 힌트로 옮길 것.")
        print()

    if metrics:
        print(f"[자료 미표기] 성능 숫자를 자료 이름 없이 쓴 줄 {len(metrics)}개:")
        for item in metrics:
            print(f"  {item}")
        print("  → 자료와 split을 같은 문장에 적을 것. 예: "
              "'B-H HTE (Dreher & Doyle) FullCV_01 held-out 기준'")
        print()

    if unsourced:
        print(f"[출처 없음] 근거 파일에 없는 숫자 {len(unsourced)}개:")
        for item in unsourced:
            print(f"  {item}")
        print("  → 문헌값이면 출처를 함께 적고 --also 로 그 파일을 넘길 것. "
              "아니면 문장에서 뺄 것.")
        print()

    if miscounts:
        print(f"[수사 불일치] 한글 수사가 표의 행 수와 다른 줄 {len(miscounts)}개:")
        for item in miscounts:
            print(f"  {item}")
        print("  → 표에 적힌 수에 맞출 것. 자리 힌트가 단계별 화학종 수를 알려 준다.")
        print()

    if particles:
        print(f"[조사] 숫자 뒤 '(으)로'가 어긋난 줄 {len(particles)}개:")
        for item in particles:
            print(f"  {item}")
        print("  → 끝자리가 0·3·6일 때만 '으로'다. 나머지는 '로'.")
        print()

    if not unsourced and not metrics and not leaked and not miscounts and not particles:
        print("통과. 보고서의 모든 숫자가 근거 파일에서 확인되고, "
              "작성 지시문이 본문에 남아 있지 않다.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
