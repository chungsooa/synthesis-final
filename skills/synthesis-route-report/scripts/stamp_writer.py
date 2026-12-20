#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stamp who actually wrote the report's sentences into its header.

The scaffold's header says the prose is a draft, because when the scaffold is
generated that is true.  Once a writing model has filled the slots the header
is wrong, and the header is exactly the line a reader checks to see which
model wrote the report.

Leaving that line to the writing model would be the same mistake as leaving a
table to it: it is a fact about the run, so code writes it.  Run this right
after filling the slots, whatever harness filled them.

    python3 stamp_writer.py --report report/x-보고서.md \
        --model "Solar Pro 4" --harness "opencode 2.6.1"

`solar_write.py` calls this itself, so it is only needed by hand when another
harness did the writing.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

LINE_RE = re.compile(r"^- \*\*문장 작성\*\*: .*$", re.MULTILINE)
# The caveat that only belongs under a draft byline.  It is an indented
# continuation line, so it has to go with the byline it explains.
CAVEAT_RE = re.compile(r"^  - 제출본의 문장은 Solar Pro 4가 .*?\n", re.MULTILINE | re.DOTALL)


def byline(model: str, harness: str | None, when: str) -> str:
    where = f", 하네스 {harness}" if harness else ""
    return (f"- **문장 작성**: {model}{where} — {when} — "
            "`synthesis-route-report` 스킬이 제시한 자리에만 작성")


# An older scaffold labelled the pipeline's timestamp just "실행 일시".  With a
# second timestamp in the header that is ambiguous, so a report written from
# that scaffold gets the clearer label here rather than a whole rerun.
OLD_RUN_RE = re.compile(r"^- \*\*실행 일시\*\*: (?P<when>\S+)\s*$", re.MULTILINE)


def stamp(text: str, model: str, harness: str | None, when: str) -> str:
    if not LINE_RE.search(text):
        raise SystemExit("머리말에 '- **문장 작성**:' 줄이 없다. "
                         "make_report.py가 만든 보고서가 맞는지 확인할 것.")
    text = CAVEAT_RE.sub("", text, count=1)
    text = OLD_RUN_RE.sub(
        lambda m: f"- **파이프라인 실행 일시**: {m.group('when')} "
                  "(표·그림·숫자를 만든 시각)", text, count=1)
    return LINE_RE.sub(byline(model, harness, when).replace("\\", "\\\\"), text, count=1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True, help="문장이 채워진 보고서 .md")
    ap.add_argument("--model", required=True, help="문장을 쓴 모델. 예: Solar Pro 4")
    ap.add_argument("--harness", default=None,
                    help="그 모델을 돌린 하네스. 예: opencode 2.6.1")
    ap.add_argument("--at", default=None,
                    help="작성 시각. 생략하면 지금 (현지 시각, 분까지)")
    args = ap.parse_args()

    when = args.at or datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    path = Path(args.report)
    out = stamp(path.read_text(encoding="utf-8"), args.model, args.harness, when)
    path.write_text(out, encoding="utf-8")
    print("머리말을 고쳤다: " + byline(args.model, args.harness, when))


if __name__ == "__main__":
    main()
