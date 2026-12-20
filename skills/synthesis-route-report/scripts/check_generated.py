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

The scaffold itself is checked first.  In the 7th Solar run the model edited
`report/x.scaffold.md` -- it put an old wording back into a MOPAC table cell so
that the scaffold would agree with its own report.  Comparing the report with a
scaffold the model has edited proves nothing, so make_report.py writes
`<scaffold>.sha256` and this script refuses to run when the scaffold no longer
matches it.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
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


def _insert_at(wanted: list[str], want: str, lines: list[str]) -> int | None:
    """Where in the report a scaffold line that the report lacks belongs.

    Right after whichever generated line precedes it in the scaffold and is
    still in the report; failing that, right before the following one.
    """
    i = wanted.index(want)
    for prev in reversed(wanted[:i]):
        if prev in lines:
            return lines.index(prev) + 1
    for nxt in wanted[i + 1:]:
        if nxt in lines:
            return lines.index(nxt)
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scaffold", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--fix", action="store_true",
                    help="바뀐 생성 줄을 뼈대의 것으로 되돌린다")
    args = ap.parse_args()

    scaffold_path = Path(args.scaffold)
    scaffold = scaffold_path.read_text(encoding="utf-8")

    fingerprint = scaffold_path.with_name(scaffold_path.name + ".sha256")
    if fingerprint.exists():
        want = fingerprint.read_text(encoding="utf-8").strip()
        have = hashlib.sha256(scaffold.encode("utf-8")).hexdigest()
        if want != have:
            print("[뼈대 변경] 뼈대 자체가 make_report.py가 만든 뒤로 바뀌었다.")
            print(f"  지문 파일: {fingerprint}")
            print(f"  기대: {want}\n  현재: {have}")
            print("\n→ 작성 모델이 뼈대를 고쳤을 수 있다. 저장소의 뼈대로 되돌리거나"
                  " make_report.py로 다시 만든 뒤 이 검사를 다시 돌릴 것."
                  " 바뀐 뼈대를 기준으로 보고서를 대조하면 아무것도 확인되지 않는다.")
            return 1
    else:
        print(f"알림: {fingerprint}가 없다. 뼈대가 그 뒤로 바뀌었는지는 확인하지 못한다"
              " (make_report.py를 다시 돌리면 생긴다).")

    report_path = Path(args.report)
    report = report_path.read_text(encoding="utf-8")
    lines = report.splitlines()
    present = {ln.strip() for ln in lines}

    wanted = generated_lines(scaffold)
    wanted_set = {ln.strip() for ln in wanted}
    missing = [ln for ln in wanted if ln.strip() not in present]
    if not missing:
        print("통과. 생성된 줄이 모두 그대로 있다. 작성 모델은 자기 자리만 고쳤다.")
        return 0

    print(f"[생성 줄 변경] 보고서에 없는 생성 줄이 {len(missing)}개다:")
    fixed = 0
    for want in missing:
        # Only a report line that is NOT itself an intact generated line can be
        # the changed counterpart.  Without this, a new table row matches its
        # neighbouring row (another valid row) and --fix overwrites that row
        # instead of adding the new one.
        candidates = [ln for ln in lines if ln.strip() not in wanted_set]
        near = difflib.get_close_matches(want, candidates, n=1, cutoff=0.6)
        print(f"\n  뼈대: {want[:160]}")
        if near:
            print(f"  보고서: {near[0][:160]}")
            if args.fix:
                lines[lines.index(near[0])] = want
                present.add(want.strip())
                fixed += 1
            continue
        # Nothing was changed: the line is new in the scaffold (a table row or a
        # figure the pipeline added).  Put it where the scaffold has it, after
        # the generated line that precedes it.
        at = _insert_at(wanted, want, lines)
        if at is None:
            print("  보고서: (자리를 찾지 못함 — 손으로 확인할 것)")
            continue
        print(f"  보고서: (없음 — 뼈대에 새로 생긴 줄이다. {at + 1}행에 넣는다)")
        if args.fix:
            lines.insert(at, want)
            present.add(want.strip())
            fixed += 1

    if args.fix and fixed:
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"\n{fixed}개를 뼈대의 줄로 되돌렸다. 다시 돌려 확인할 것.")
        return 0
    print("\n→ 보고서를 손으로 고치지 말고 --fix로 되돌리거나 문장을 다시 생성할 것.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
