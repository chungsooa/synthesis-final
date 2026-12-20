#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill the report's prose slots with Solar Pro 4.

`make_report.py` writes everything that has to be identical on every run -- the
tables, the figures, the provenance labels -- and leaves the prose as marked
slots.  This script hands each slot to Solar Pro 4 together with the report text
around it, so the model writes from the generated numbers rather than from
memory, and puts the answer back in place.

That split is what makes the report reproducible: rerun the pipeline and this
script and the same report comes out, and **the way it is written is changed by
editing `references/writing_style.md`, never by editing the report**.

Requires an Upstage API key in the environment:

    export UPSTAGE_API_KEY=...        # never write the key into a file or a chat
    python3 solar_write.py --in report/x-보고서.md --out report/x-보고서.md

The key is read from the environment and nowhere else.  It is never printed,
never written to disk, and never included in the output.

The API is OpenAI-compatible (https://api.upstage.ai/v1), so this uses plain
urllib and needs no extra package.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stamp_writer  # noqa: E402  (same directory, no package)

API_URL = os.environ.get("UPSTAGE_BASE_URL", "https://api.upstage.ai/v1") + "/chat/completions"
MODEL = os.environ.get("SOLAR_MODEL", "solar-pro-4")

# The slot as make_report.py writes it: an HTML comment carrying the hint, then
# a visible placeholder line so a half-finished report is obvious on sight.
SLOT_RE = re.compile(
    r"^>\s*\*\*\[WRITE\s*\d+\]\*\*\s*(?P<hint>.*?)(?:\s*←[^\n]*)?\n",
    re.MULTILINE,
)

SYSTEM = """당신은 유기합성 보고서를 쓰는 한국어 작성자다.
주어진 보고서 맥락과 문체 규칙만 사용해 지정된 자리의 문장을 쓴다.

반드시 지킬 것:
- 맥락에 없는 숫자, 모델 이름, 문헌을 새로 만들지 않는다. 맥락의 표와 그림 캡션에 있는 값만 쓴다.
- 맥락이 "예측하지 못함" 또는 "적용범위 밖"이라고 적은 것을 수치로 바꿔 쓰지 않는다.
- 성능 숫자를 쓸 때는 자료 이름과 split을 같은 문장에 적는다.
- 제목, 머리말, 표, 그림, 목록 기호를 새로 만들지 않는다. 본문 문단만 쓴다.
- "작성 필요", "아래와 같이" 같은 메타 표현을 쓰지 않는다.
- 요청받은 분량만 쓴다. 한 문단을 요청하면 한 문단만 쓴다.
"""


def _post(payload: dict, api_key: str, timeout: int) -> dict:
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def ask(hint: str, context: str, style: str, api_key: str,
        timeout: int = 120, retries: int = 3,
        reasoning_effort: str | None = None) -> str:
    user = (
        "## 문체 규칙\n\n" + style +
        "\n\n## 보고서 맥락 (바로 앞부분)\n\n" + context +
        "\n\n## 지금 쓸 내용\n\n" + hint +
        "\n\n위 자리에 들어갈 본문만 쓰시오."
    )
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
        ],
        "temperature": 0.2,
    }
    # Solar Pro 4 has reasoning off unless reasoning_effort is sent.  It is a
    # setting that changes the output, so the report records which value was
    # used rather than leaving it to the default.
    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            data = _post(payload, api_key, timeout)
            return data["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:300]
            last = RuntimeError(f"HTTP {exc.code}: {body}")
            # 4xx other than rate limiting will not get better by waiting.
            if exc.code not in (408, 429) and exc.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
            last = exc
        if attempt < retries:
            time.sleep(2 * attempt)
    raise RuntimeError(f"Solar 호출 실패: {last}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="src", required=True, help="make_report.py가 만든 뼈대")
    ap.add_argument("--out", required=True, help="문장을 채운 보고서")
    ap.add_argument("--style", help="문체 규칙 파일 (기본값 references/writing_style.md)")
    ap.add_argument("--context-chars", type=int, default=3500,
                    help="각 슬롯에 함께 보낼 앞부분 길이")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--reasoning-effort",
                    choices=["none", "minimal", "low", "medium", "high",
                             "xhigh", "max"],
                    help="Solar Pro 4의 reasoning_effort. 주지 않으면 모형 기본값"
                         "(꺼짐)이다. none·minimal은 꺼짐, low 이상이 켜짐이다.")
    ap.add_argument("--writer-name", default="Solar Pro 4",
                    help="머리말에 적을 작성 모델 이름")
    ap.add_argument("--harness", default="solar_write.py (Upstage API)",
                    help="머리말에 적을 하네스")
    ap.add_argument("--dry-run", action="store_true",
                    help="호출하지 않고 슬롯 수와 힌트만 보여준다")
    args = ap.parse_args()

    src = Path(args.src)
    text = src.read_text(encoding="utf-8")
    slots = list(SLOT_RE.finditer(text))
    print(f"슬롯 {len(slots)}개")

    if args.dry_run:
        for i, m in enumerate(slots, 1):
            print(f"  {i:2d}. {m.group('hint')[:90]}")
        return 0

    if not slots:
        print("채울 슬롯이 없다. 이미 작성된 보고서인지 확인할 것.")
        return 0

    api_key = os.environ.get("UPSTAGE_API_KEY")
    if not api_key:
        print("UPSTAGE_API_KEY가 환경변수에 없다.\n"
              "  export UPSTAGE_API_KEY=...  로 넣고 다시 실행할 것.\n"
              "  키를 파일이나 대화에 쓰지 않는다.", file=sys.stderr)
        return 2

    style_path = Path(args.style) if args.style else (
        Path(__file__).resolve().parent.parent / "references" / "writing_style.md")
    style = style_path.read_text(encoding="utf-8")
    print(f"문체 규칙: {style_path}")
    print(f"모델: {MODEL}")
    print("reasoning_effort: "
          + (args.reasoning_effort or "주지 않음 (Solar Pro 4 기본값은 꺼짐)"))
    print(f"슬롯마다 함께 보내는 앞부분: {args.context_chars}자\n")

    # Rebuild the document left to right so each slot sees the prose already
    # written above it, not just the generated scaffold.
    out: list[str] = []
    cursor = 0
    failures = 0
    t0 = time.time()
    for i, m in enumerate(slots, 1):
        out.append(text[cursor:m.start()])
        written = "".join(out)
        context = written[-args.context_chars:]
        hint = m.group("hint")
        print(f"[{i}/{len(slots)}] {hint[:70]}...", flush=True)
        try:
            prose = ask(hint, context, style, api_key, args.timeout,
                        reasoning_effort=args.reasoning_effort)
        except RuntimeError as exc:
            # Leave the slot in place rather than inventing prose: a visible
            # gap is recoverable, a fabricated paragraph is not.
            print(f"    실패: {exc}", file=sys.stderr)
            out.append(m.group(0))
            failures += 1
            cursor = m.end()
            continue
        out.append(prose + "\n")
        cursor = m.end()
    out.append(text[cursor:])

    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Who wrote the sentences is a fact about this run, so code writes it into
    # the header rather than leaving the scaffold's draft byline in place.
    written = "".join(out)
    if not failures:
        written = stamp_writer.stamp(
            written, args.writer_name, args.harness,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    dest.write_text(written, encoding="utf-8")
    print(f"\n{dest} ({time.time() - t0:.0f}초)")
    if failures:
        print(f"슬롯 {failures}개를 채우지 못해 그대로 남겼다. "
              "docs/failures.md에 기록하고 다시 실행할 것.", file=sys.stderr)
        return 1
    print("모든 슬롯을 채웠다. check_numbers.py로 숫자를 점검할 것.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
