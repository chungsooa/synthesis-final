#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the report's claims against what the run actually found.

`check_numbers.py` checks numbers and `check_generated.py` checks that the
generated lines survived.  Neither sees a sentence the writing model composed
itself that says the opposite of the data:

    "수율 모델의 적용범위 안에서는 모델 수율을 비교할 수 없으므로…"

Every step of this run is **outside** the domain, so there is no model yield at
all -- the sentence inverts the finding while using no number and no generated
line.  Solar wrote exactly that in two sections of the 4th run.

The check is deliberately narrow.  It reads results.json, works out the few
facts that the report keeps restating, and flags sentences that assert the
opposite.  A claim it cannot decide from the data is not checked at all.

    python3 check_claims.py --report report/x-보고서.md --results runs/x/results.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The inversion has a shape: it blames *being inside* the domain for the
# missing yield.  "적용범위 안에서는 모델 수율을 비교할 수 없으므로" is wrong;
# "적용범위 안에서는 잘 맞는다" and "적용범위 안의 같은 반응 1건" are not, and
# neither is "적용범위 안에 들지 않는다".  So the pattern needs both halves: the
# words 적용범위 안, then a missing-yield clause close behind.
INVERTED = re.compile(
    r"적용범위\s*안(?!에\s*들지|이\s*아니)[^.。\n]{0,40}?"
    r"(수율[^.。\n]{0,20}?(없|비교할 수 없|내지 못|읽을 수 없)"
    r"|(없|비교할 수 없)[^.。\n]{0,10}?수율)")


def domain_facts(results: dict) -> tuple[int, int]:
    """(steps outside the applicability domain, steps in total)."""
    outside = total = 0
    for route in results.get("routes", []):
        for est in route.get("yields", {}).get("per_step", []):
            total += 1
            in_domain = False
            for e in est.get("estimates", []):
                if e.get("applicability", {}).get("in_domain"):
                    in_domain = True
            if not in_domain:
                outside += 1
    return outside, total


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True)
    ap.add_argument("--results", required=True)
    args = ap.parse_args()

    results = json.loads(Path(args.results).read_text(encoding="utf-8"))
    outside, total = domain_facts(results)
    report = Path(args.report).read_text(encoding="utf-8")

    bad: list[str] = []
    if total and outside == total:
        # Nothing in this run is inside the domain, and no model yield exists.
        for i, line in enumerate(report.splitlines(), 1):
            if line.startswith(("|", ">", "!")):
                continue
            m = INVERTED.search(line)
            if m:
                bad.append(f"{i}: …{line[max(0, m.start() - 20):m.end() + 20]}…\n"
                           f"      이 실행은 {total}단계 전부가 적용범위 **밖**이고, "
                           "그래서 모델 수율이 없다. 원인과 결과가 뒤집혔다.")
            if re.search(r"모델 수율이\s*있다|모델 수율이\s*있음", line):
                bad.append(f"{i}: …{line[:90]}…\n"
                           "      이 실행에는 모델이 낸 수율이 하나도 없다.")

    if not bad:
        print("통과. 실행 결과와 어긋나는 주장을 찾지 못했다.")
        return 0
    print(f"[주장 모순] 실행 결과와 반대로 쓴 문장 {len(bad)}개:")
    for item in bad:
        print(f"  {item}")
    print("\n→ 보고서를 손으로 고치지 말고, 해당 자리의 힌트를 고쳐 문장을 다시 생성할 것.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
