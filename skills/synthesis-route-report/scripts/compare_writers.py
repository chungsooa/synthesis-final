#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare two filled reports written from the same scaffold.

The point of the harness comparison (section 8.5) is a claim that can be
checked: *the tables, figures and numbers are the skill's, so they come out the
same whatever writes the prose; only the sentences differ.*  Running two
harnesses proves nothing unless someone verifies that.  `diff` alone does not,
because it mixes the sentences -- which are supposed to differ -- in with the
generated lines, which are not.

So this splits both reports against the scaffold and reports the two halves
separately:

* **생성 줄** (tables, captions, labels, pipeline sentences) -- these must be
  identical in both reports.  Any difference is a writer that edited output it
  was told to leave alone, and the line is printed.
* **문장 자리** -- per slot, whether each report filled it, and how long each
  sentence is.  Differences here are expected and are only summarised.

    python3 compare_writers.py --scaffold report/x.scaffold.md \\
        --a report/x-보고서.md --label-a "Solar Pro 4" \\
        --b report/x-보고서.codex.md --label-b "Codex"

Exit status is 0 when every generated line matches in both reports, 1 when it
does not.  A filled slot count that differs is reported but does not fail the
run: that is the writers' business, not the skill's.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SLOT_RE = re.compile(r"^>\s*\*\*\[WRITE\s*(\d+)\]\*\*")
# The same lines check_generated.py exempts: a later step rewrites them on
# purpose, and they name the writer, so they are expected to differ.
EXEMPT = ("- **문장 작성**:", "- **파이프라인 실행 일시**:", "- **실행 일시**:",
          "  - 제출본의 문장은")


def split(text: str) -> tuple[list[str], int]:
    """(generated lines, number of WRITE slots) for one document."""
    generated, slots = [], 0
    for line in text.splitlines():
        if not line.strip():
            continue
        if SLOT_RE.match(line):
            slots += 1
            continue
        if line.startswith(EXEMPT):
            continue
        generated.append(line)
    return generated, slots


def prose_volume(text: str, generated: set[str]) -> tuple[int, int]:
    """(lines that are the writer's own, characters in them)."""
    own = [ln for ln in text.splitlines()
           if ln.strip() and ln not in generated and not SLOT_RE.match(ln)
           and not ln.startswith(EXEMPT)]
    return len(own), sum(len(ln) for ln in own)


def report_on(label: str, path: Path, scaffold_generated: list[str]) -> tuple[bool, int]:
    text = path.read_text(encoding="utf-8")
    generated, slots_left = split(text)
    present = set(generated)
    missing = [ln for ln in scaffold_generated if ln not in present]
    ok = not missing
    print(f"[{label}] {path}")
    print(f"  생성 줄 {len(scaffold_generated) - len(missing)}/"
          f"{len(scaffold_generated)} 일치, 남은 자리 표시 {slots_left}개")
    n_lines, n_chars = prose_volume(text, set(scaffold_generated))
    print(f"  작성 모델이 쓴 줄 {n_lines}개, {n_chars:,}자")
    for ln in missing[:20]:
        print(f"    없거나 바뀐 생성 줄: {ln[:100]}")
    if len(missing) > 20:
        print(f"    ... 그리고 {len(missing) - 20}줄 더")
    return ok, n_chars


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scaffold", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--label-a", default="A")
    ap.add_argument("--label-b", default="B")
    args = ap.parse_args()

    scaffold_generated, n_slots = split(
        Path(args.scaffold).read_text(encoding="utf-8"))
    print(f"뼈대: 생성 줄 {len(scaffold_generated)}개, 문장 자리 {n_slots}개\n")

    ok_a, chars_a = report_on(args.label_a, Path(args.a), scaffold_generated)
    print()
    ok_b, chars_b = report_on(args.label_b, Path(args.b), scaffold_generated)

    print()
    if ok_a and ok_b:
        print("표·그림·숫자는 두 결과물이 같다. 다른 것은 문장뿐이다 "
              f"({args.label_a} {chars_a:,}자 / {args.label_b} {chars_b:,}자).")
        return 0
    print("생성 줄이 어긋난다. 위에 적힌 줄을 check_generated.py --fix로 되돌린 뒤 "
          "다시 비교할 것.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
