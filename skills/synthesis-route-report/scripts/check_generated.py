#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that the writing model changed only its own slots.

Everything in the scaffold except the `> **[WRITE n]**` lines is generated:
tables, figures, provenance labels, and the sentences the pipeline prints from
results.json.  The writing model is told to touch none of it.  It does anyway.

In the 4th Solar run two generated sentences came back with 없다 turned into
있다 -- "3 of 3 steps are outside the applicability domain, so there **is** a
model yield" -- which is the opposite of what the pipeline computed.  Three
more lines had been restyled or translated.  None of that is visible to
`check_numbers.py`, because no number changed.

So this compares the finished report against the scaffold line by line and
reports every generated line that did not survive.  With --fix it puts the
generated line back; the model's own slots are never touched.

    python3 check_generated.py --scaffold report/x.scaffold.md \\
        --report report/x-보고서.md [--fix]

Header lines that a later step legitimately rewrites (the byline and the
pipeline timestamp, both stamped by stamp_writer.py) are exempt.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

SLOT_RE = re.compile(r"^>\s*\*\*\[WRITE\s*\d+\]\*\*")
# Rewritten on purpose after the scaffold is made.
EXEMPT = ("- **문장 작성**:", "- **파이프라인 실행 일시**:", "- **실행 일시**:",
          # The draft caveat under the byline; stamp_writer.py deletes it once
          # a real model has written the prose.
          "  - 제출본의 문장은")


def generated_lines(scaffold: str) -> list[str]:
    out = []
    for line in scaffold.splitlines():
        if not line.strip() or SLOT_RE.match(line):
            continue
        if line.startswith(EXEMPT):
            continue
        out.append(line)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scaffold", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--fix", action="store_true",
                    help="바뀐 생성 줄을 뼈대의 것으로 되돌린다")
    args = ap.parse_args()

    scaffold = Path(args.scaffold).read_text(encoding="utf-8")
    report_path = Path(args.report)
    report = report_path.read_text(encoding="utf-8")
    lines = report.splitlines()
    present = {ln.strip() for ln in lines}

    missing = [ln for ln in generated_lines(scaffold) if ln.strip() not in present]
    if not missing:
        print("통과. 생성된 줄이 모두 그대로 있다. 작성 모델은 자기 자리만 고쳤다.")
        return 0

    print(f"[생성 줄 변경] 작성 모델이 자기 자리 밖의 줄 {len(missing)}개를 고쳤다:")
    fixed = 0
    for want in missing:
        near = difflib.get_close_matches(want, lines, n=1, cutoff=0.6)
        print(f"\n  뼈대: {want[:160]}")
        if near:
            print(f"  보고서: {near[0][:160]}")
            if args.fix:
                lines[lines.index(near[0])] = want
                fixed += 1
        else:
            print("  보고서: (해당 줄을 찾지 못함 — 손으로 확인할 것)")

    if args.fix and fixed:
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"\n{fixed}개를 뼈대의 줄로 되돌렸다. 다시 돌려 확인할 것.")
        return 0
    print("\n→ 보고서를 손으로 고치지 말고 --fix로 되돌리거나 문장을 다시 생성할 것.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
