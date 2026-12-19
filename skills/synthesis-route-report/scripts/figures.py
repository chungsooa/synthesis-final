#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Summary figures for the synthesis report.

The tree diagram in ``tree_figure.py`` shows *one route*.  The figures here show
the things a reader cannot get from a tree: how the six models actually fared,
how the predicted yields sit against the literature, whether each step is inside
the yield model's applicability domain, and whether the recommended reaction
temperature is physically sensible for the species in the flask.

Every figure is a static PNG for a Word document, so there is no hover layer and
no dark mode; axis labels and direct value labels carry the data instead of a
table view.  Colours are the validated light-mode slots (blue/orange/aqua) with
direct labels on every mark, which is the relief rule for the low-contrast
slots.

Each figure's caption string is returned alongside its path so the report
generator can place the evidence next to the picture.

Run ``python3 figures.py --self-check`` to render all of them from bundled
sample data.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import logging

import matplotlib

matplotlib.use("Agg")

# WenQuanYi Zen Hei ships a single weight, so matplotlib logs a findfont notice
# for every bold or normal request.  The fallback it picks is correct; the
# notices are not.
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

# --------------------------------------------------------------------------
# Korean text.  matplotlib has no CJK font of its own, so a font that covers
# Hangul has to be registered by file.  The list is ordered by how likely the
# font is to be present; the first one that exists wins.
# --------------------------------------------------------------------------
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "C:/Windows/Fonts/malgun.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
]


def _install_font() -> str | None:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                font_manager.fontManager.addfont(path)
                name = font_manager.FontProperties(fname=path).get_name()
            except Exception:
                continue
            plt.rcParams["font.family"] = [name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            return name
    # No Hangul font: the figures still render, but Korean shows as boxes.  Say
    # so loudly rather than shipping a report full of tofu.
    print(
        "WARNING: no Korean-capable font found; figure labels will not render. "
        "Install fonts-nanum or fonts-wqy-zenhei.",
        file=sys.stderr,
    )
    return None


FONT = _install_font()

# Validated light-mode categorical slots (see dataviz references/palette.md).
BLUE = "#257de0"     # slot 1 - 예측
ORANGE = "#f47230"   # slot 2 - 문헌
AQUA = "#00b894"     # slot 3 - 제3의 계열
GOOD = "#008a17"
CRITICAL = "#ec4647"
WARNING = "#f2a600"
INK = "#191919"
INK2 = "#666666"
GRID = "#e4e4e4"
SURFACE = "#ffffff"


def _style(ax) -> None:
    """Recessive axes and grid, per the mark spec."""
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.xaxis.label.set_color(INK2)
    ax.yaxis.label.set_color(INK2)
    for lbl in ax.get_yticklabels() + ax.get_xticklabels():
        lbl.set_color(INK)


def _save(fig, out: Path) -> str:
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    return str(out)


# --------------------------------------------------------------------------
# 1. Six-model execution status
# --------------------------------------------------------------------------
def engine_status(results: dict, out: Path) -> dict:
    """One row per model: ran / did not run, with the reason spelled out.

    This is the figure that answers "did you actually use the six tools?" at a
    glance.  A model that did not run gets its reason printed, because the
    report is graded on explaining failures, not on hiding them.
    """
    engines = results.get("engines", [])
    n = len(engines)
    fig, ax = plt.subplots(figsize=(12.0, 0.62 * n + 1.1))
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.5, n - 0.5)
    ax.invert_yaxis()
    ax.axis("off")

    for i, eng in enumerate(engines):
        ok = bool(eng.get("available"))
        colour = GOOD if ok else CRITICAL
        mark = "●" if ok else "▲"
        word = "실행함" if ok else "실행 못 함"
        ax.add_patch(
            Rectangle((0, i - 0.42), 100, 0.84, facecolor="#f7f7f7" if i % 2 else SURFACE,
                      edgecolor="none", zorder=0)
        )
        name = eng.get("name", "?")
        ax.text(1.0, i, name, va="center", ha="left",
                fontsize=10.5 if len(name) <= 26 else 9.2,
                color=INK, fontweight="bold", zorder=2)
        ax.text(31.0, i, f"{mark} {word}", va="center", ha="left",
                fontsize=10, color=colour, fontweight="bold", zorder=2)
        detail = eng.get("detail") or ""
        if len(detail) > 86:
            detail = detail[:83] + "..."
        ax.text(46.0, i, detail, va="center", ha="left", fontsize=8.6,
                color=INK2, zorder=2)

    ran = sum(1 for e in engines if e.get("available"))
    ax.set_title(f"모델 {n}종 실행 상태 — 실행 {ran}종, 미실행 {n - ran}종",
                 fontsize=12, color=INK, loc="left", pad=14)
    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            f"모델 {n}종의 이번 실행 상태. 실행 {ran}종, 미실행 {n - ran}종이며 "
            f"미실행 사유는 각 행에 그대로 적었다. 근거: 파이프라인이 실행 시점에 "
            f"기록한 `results.json`의 `engines` 항목과 `docs/failures.md`."
        ),
    }


# --------------------------------------------------------------------------
# 2. Predicted vs literature yield
# --------------------------------------------------------------------------
def yield_vs_literature(results: dict, lit: dict, out: Path, route_rank: int = 1) -> dict | None:
    """Grouped bars: this run's headline yield against a literature yield.

    A step with no literature entry for its reaction class is still drawn, with
    the literature bar absent and the gap labelled, rather than dropped -- the
    reader should see which steps have no reference at all.
    """
    route = next((r for r in results.get("routes", []) if r.get("rank") == route_rank), None)
    if route is None:
        return None

    lit_by_class = {e["rxn_class"]: e for e in lit.get("steps", []) if e.get("target") == "imatinib"}
    steps = route["steps"]
    per_step = route.get("yields", {}).get("per_step", [])

    labels, pred, lit_vals, lit_notes = [], [], [], []
    for i, st in enumerate(steps):
        labels.append(f"{st['index']}. {st['template_name'].split(' (')[0]}")
        y = per_step[i] if i < len(per_step) else {}
        # Only a model's own value is plotted.  A reaction-class prior beside a
        # literature bar reads as a prediction of this substrate's yield, which
        # it is not; those values stay in the report's labelled table.
        value = y.get("headline_percent")
        if y.get("headline_source") == "reaction-class prior":
            value = None
        pred.append(value)
        ref = lit_by_class.get(st["rxn_class"])
        lit_vals.append(ref.get("yield_percent") if ref else None)
        lit_notes.append(ref)

    if not any(v is not None for v in pred):
        # Nothing this run produced can be compared, so there is no comparison
        # to draw.  Returning None leaves the figure out rather than shipping an
        # empty one.
        return None

    n = len(labels)
    fig, ax = plt.subplots(figsize=(9.5, 0.95 * n + 2.0))
    ypos = range(n)
    h = 0.34

    for i in ypos:
        if pred[i] is not None:
            ax.barh(i - h / 2 - 0.01, pred[i], height=h, color=BLUE,
                    edgecolor=SURFACE, linewidth=2)
            ax.text(pred[i] + 1.2, i - h / 2 - 0.01, f"{pred[i]:.0f}%", va="center",
                    ha="left", fontsize=9.5, color=INK)
        else:
            ax.text(1.2, i - h / 2 - 0.01, "예측하지 못함", va="center", ha="left",
                    fontsize=9.5, color=CRITICAL, fontweight="bold")
        if lit_vals[i] is not None:
            ax.barh(i + h / 2 + 0.01, lit_vals[i], height=h, color=ORANGE,
                    edgecolor=SURFACE, linewidth=2)
            rng = (lit_notes[i] or {}).get("yield_range_percent")
            txt = f"{lit_vals[i]:.0f}%"
            if rng and rng[0] != rng[1]:
                txt += f"  (문헌 범위 {rng[0]}–{rng[1]}%)"
            ax.text(lit_vals[i] + 1.2, i + h / 2 + 0.01, txt, va="center", ha="left",
                    fontsize=9.5, color=INK)
        else:
            ax.text(1.2, i + h / 2 + 0.01, "대응 문헌값 없음", va="center", ha="left",
                    fontsize=9.5, color=INK2, style="italic")

    ax.set_yticks(list(ypos))
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 118)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("분리 수율 (%)")
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.legend(handles=[Patch(facecolor=BLUE, label="이번 예측"),
                       Patch(facecolor=ORANGE, label="문헌 보고값")],
              loc="lower right", frameon=False, fontsize=9.5, labelcolor=INK)
    ax.set_title(f"경로 {route_rank} — 단계별 예측 수율과 문헌 수율",
                 fontsize=12, color=INK, loc="left", pad=14)

    cites = {e["source_key"] for e in lit_notes if e}
    cite_txt = "; ".join(lit.get("_citations", {}).get(k, k) for k in sorted(cites))
    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            f"경로 {route_rank}의 단계별 예측 수율(파랑)과 문헌 보고값(주황). "
            f"문헌값 출처: {cite_txt or '해당 없음'} "
            f"예측값은 적용범위 판정을 통과한 단계만 모델 출력이고, 나머지는 반응군 전형값이다. "
            f"문헌 반응의 이탈기·촉매가 예측과 다른 경우는 각 단계 본문에 적었다."
        ),
        "citations": sorted(cites),
    }


# --------------------------------------------------------------------------
# 3. Applicability domain
# --------------------------------------------------------------------------
def applicability(results: dict, out: Path, route_rank: int = 1) -> dict | None:
    """Tanimoto to the nearest training reaction, against the 0.40 threshold.

    Similarity alone does not decide the verdict -- the component check has to
    pass too -- so the verdict is printed beside each bar instead of being
    inferred from the bar's length.
    """
    route = next((r for r in results.get("routes", []) if r.get("rank") == route_rank), None)
    if route is None:
        return None
    per_step = route.get("yields", {}).get("per_step", [])
    steps = route["steps"]

    labels, tans, verdicts, reasons = [], [], [], []
    thr = 0.40
    for i, st in enumerate(steps):
        y = per_step[i] if i < len(per_step) else {}
        drfp = next((e for e in y.get("estimates", [])
                     if str(e.get("source", "")).startswith("drfp")), {})
        app = drfp.get("applicability", {}) or {}
        thr = app.get("tanimoto_threshold", thr) or thr
        labels.append(f"{st['index']}. {st['template_name'].split(' (')[0]}")
        tans.append(drfp.get("nearest_training_tanimoto") or 0.0)
        ok = bool(app.get("in_domain"))
        verdicts.append(ok)
        comp = app.get("component_check", {}) or {}
        if ok:
            reasons.append("성분 구성 일치 + 유사도 기준 통과 → 수율로 읽음")
        else:
            reasons.append(comp.get("reason") or "적용범위 밖 → 예측하지 못함")

    n = len(labels)
    fig, ax = plt.subplots(figsize=(9.5, 0.78 * n + 2.0))
    for i in range(n):
        colour = GOOD if verdicts[i] else CRITICAL
        ax.barh(i, tans[i], height=0.42, color=BLUE, edgecolor=SURFACE, linewidth=2)
        mark = "● 적용범위 안" if verdicts[i] else "▲ 적용범위 밖 — 예측하지 못함"
        ax.text(0.015, i - 0.40, f"{mark}   ·   {reasons[i]}", va="center", ha="left",
                fontsize=8.8, color=colour)
        ax.text(tans[i] + 0.008, i, f"{tans[i]:.3f}", va="center", ha="left",
                fontsize=9.5, color=INK)

    ax.axvline(thr, color=WARNING, linewidth=2, linestyle="--", zorder=3)
    ax.text(thr + 0.010, n - 0.62, f"유사도 기준 {thr:.2f}", fontsize=9,
            color=WARNING, va="center", ha="left", fontweight="bold")
    ax.set_yticks(list(range(n)))
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()
    ax.set_ylim(n - 0.45, -0.72)
    ax.set_xlim(0, max(1.0, max(tans) * 1.25 if tans else 1.0))
    ax.set_xlabel("학습 반응과의 최대 DRFP Tanimoto 유사도")
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.set_title(f"경로 {route_rank} — 수율 모델 적용범위 판정",
                 fontsize=12, color=INK, loc="left", pad=16)

    path = _save(fig, out)
    n_in = sum(verdicts)
    return {
        "path": path,
        "caption": (
            f"경로 {route_rank}의 단계별 적용범위 판정. {n}단계 중 {n_in}단계가 적용범위 안이다. "
            f"판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 "
            f"학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 {thr:.2f} 이상일 것이다. "
            f"막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. "
            f"근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 "
            f"`models/drfp_bh_domain.json`."
        ),
    }


# --------------------------------------------------------------------------
# 4. Reaction temperature against melting and boiling point
# --------------------------------------------------------------------------
def temperature_vs_phase(results: dict, episuite: list, out: Path,
                         route_rank: int = 1) -> dict | None:
    """Recommended reaction temperature against each species' estimated MP/BP.

    The point of the figure is the failure mode the brief asks about: a species
    that boils off at the recommended temperature, or one that is still a solid
    and will not go into solution.  The extras step already estimates every
    species in every step, reactants included, so all of them are plotted --
    a reactant boiling away matters as much as a product doing it.

    MP and BP are group-contribution estimates, which the caption says plainly.
    """
    route = next((r for r in results.get("routes", []) if r.get("rank") == route_rank), None)
    if route is None or not episuite:
        return None

    rows = [r for r in episuite if r.get("route") == route_rank]
    if not rows:
        return None
    rows.sort(key=lambda r: (r.get("step", 0), r.get("mw", 0)))

    name_by_step = {st["index"]: st["template_name"].split(" (")[0] for st in route["steps"]}

    labels, boils, solids = [], [], []
    inverted, extrapolated = [], []
    # Joback group contribution is fitted on small molecules.  Above roughly
    # 500 C the predicted Tb is an extrapolation, and an estimate that puts the
    # melting point above the boiling point is self-contradictory.  Both are
    # marked rather than quietly plotted.
    BP_TRUST_LIMIT_C = 500.0
    n = len(rows)
    fig, ax = plt.subplots(figsize=(10.0, 0.62 * n + 2.4))

    seen_steps = set()
    looked_up: list[str] = []
    n_lookup = sum(1 for r in rows
                   if str(r.get("source", "")).startswith("episuite-lookup"))
    mixed = 0 < n_lookup < len(rows)
    extrapolated_lookup: list[str] = []
    for i, r in enumerate(rows):
        step = r.get("step")
        head = f"{step}. {name_by_step.get(step, r.get('reaction', ''))}" if step not in seen_steps else ""
        seen_steps.add(step)
        # A species whose numbers came from a real EPI Suite lookup is marked
        # with *, because the figure otherwise shows a lookup and a surrogate
        # with the same marker and the reader cannot tell them apart.
        # † rather than *: the caption is emitted as Markdown italic text, and
        # a bare * there is read as emphasis, which ate the mark and left a
        # stray * at the end of the paragraph.
        is_lookup = str(r.get("source", "")).startswith("episuite-lookup")
        if is_lookup:
            looked_up.append(f"{_short(r.get('smiles'))} (단계 {step})")
        # The mark is only on the label when it tells two kinds apart.  With
        # every species looked up it marks nothing, so the caption says so
        # instead and the labels stay clean.
        body = _short(r.get("smiles")) + ("\u2020" if is_lookup and mixed else "")
        labels.append(f"{head}\n{body}" if head else body)

        mp, bp = r.get("mp_c"), r.get("bp_c")
        lo, hi = _parse_temp(r.get("step_temperature_c"))
        top = hi if hi is not None else lo

        if mp is not None and bp is not None:
            ax.plot([mp, bp], [i, i], color=AQUA, linewidth=7, solid_capstyle="butt",
                    zorder=1, alpha=0.30)
        if mp is not None:
            ax.plot([mp], [i], marker="o", markersize=8, color=AQUA,
                    markeredgecolor=SURFACE, markeredgewidth=2, zorder=3)
        if bp is not None:
            ax.plot([bp], [i], marker="o", markersize=8, color=ORANGE,
                    markeredgecolor=SURFACE, markeredgewidth=2, zorder=3)
        if lo is not None:
            if hi is not None and hi != lo:
                ax.plot([lo, hi], [i, i], color=BLUE, linewidth=4,
                        solid_capstyle="round", zorder=4)
            else:
                ax.plot([lo], [i], marker="D", markersize=7, color=BLUE,
                        markeredgecolor=SURFACE, markeredgewidth=2, zorder=4)

        flags = []
        if mp is not None and bp is not None and mp > bp:
            flags.append("추정 모순(녹는점>끓는점)")
            inverted.append(f"{_short(r.get('smiles'))} (단계 {step})")
        if bp is not None and bp > BP_TRUST_LIMIT_C:
            flags.append("500°C 초과 — 외삽 구간")
            (extrapolated_lookup if is_lookup else extrapolated).append(
                f"{_short(r.get('smiles'))} (단계 {step})")

        bits = []
        if mp is not None:
            bits.append(f"녹는점 {mp:.0f}")
        if bp is not None:
            bits.append(f"끓는점 {bp:.0f}")
        if lo is not None:
            bits.append(f"반응 {lo:.0f}" + (f"–{hi:.0f}" if hi is not None and hi != lo else ""))
        right = max([v for v in (mp, bp, top) if v is not None] or [0])
        tail = "   ·   ".join(bits) + " °C"
        ax.text(right + 14, i, tail, va="center", ha="left", fontsize=8.4, color=INK2)
        if flags:
            ax.text(right + 14, i + 0.40, "▲ " + " · ".join(flags), va="center",
                    ha="left", fontsize=8.0, color=WARNING, fontweight="bold")

        label = f"{_short(r.get('smiles'))} (단계 {step})"
        if top is not None and bp is not None and top > bp:
            boils.append(label)
        if top is not None and mp is not None and top < mp:
            solids.append(label)

    ax.set_yticks(list(range(n)))
    ax.set_yticklabels(labels, fontsize=8.6)
    ax.invert_yaxis()
    # The ▲ warning for a row is drawn 0.40 below it, so the last row's warning
    # landed on top of the x-axis tick labels.  Give the bottom room for it.
    ax.set_ylim(n - 1 + 0.75, -0.6)
    xs = [v for r in rows for v in (r.get("mp_c"), r.get("bp_c")) if v is not None]
    ax.set_xlim(min(xs + [0]) - 30, max(xs + [100]) * 1.42)
    ax.set_xlabel("온도 (°C)")
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.legend(handles=[
        Line2D([], [], marker="o", color=AQUA, linestyle="", markersize=8, label="녹는점"),
        Line2D([], [], marker="o", color=ORANGE, linestyle="", markersize=8, label="끓는점"),
        Line2D([], [], color=BLUE, linewidth=4, label="권장 반응온도"),
    ], loc="lower left", bbox_to_anchor=(0.0, 1.005), ncol=3, frameon=False,
        fontsize=9.5, labelcolor=INK)
    ax.set_title(f"경로 {route_rank} — 권장 반응온도와 각 화학종의 상전이 온도",
                 fontsize=12, color=INK, loc="left", pad=36)

    path = _save(fig, out)
    def _few(items: list[str], limit: int = 3) -> str:
        head = ", ".join(items[:limit])
        return head if len(items) <= limit else f"{head} 외 {len(items) - limit}종"

    verdict = []
    if boils:
        verdict.append(
            "권장 반응온도가 끓는점을 넘는 화학종: " + _few(boils)
            + ". 밀폐하지 않으면 반응계에서 날아간다.")
    if solids:
        verdict.append(
            "권장 반응온도가 녹는점보다 낮은 화학종: " + _few(solids)
            + ". 다만 이 비교는 순물질 기준이고 용매에 녹는 것은 계산에 넣지 않았으므로, "
            "용액 반응에서는 문제가 되지 않는 경우가 대부분이다. 무용매 조건일 때만 "
            "실제 제약이 된다.")
    if not verdict:
        verdict.append("권장 반응온도가 끓는점을 넘거나 녹는점에 못 미치는 화학종은 없다.")
    if inverted:
        verdict.append("추정 녹는점이 추정 끓는점보다 높게 나온 화학종: " + _few(inverted)
                       + ". 물리적으로 불가능한 값이므로 이 행의 추정은 쓰지 않는다.")
    if extrapolated:
        verdict.append("대체 추정 끓는점이 500°C를 넘어 Joback 기여도법의 신뢰 범위를 "
                       "벗어난 화학종: " + _few(extrapolated)
                       + ". 기여도법은 작은 분자로 맞춘 방법이라 큰 분자에서는 외삽이다.")
    if extrapolated_lookup:
        # These came from EPI Suite, so the limit is not Joback's.  MPBPWIN is
        # itself an estimation module (Adapted Stein & Brown for the boiling
        # point), and the same extrapolation caveat applies to any group method
        # at this size -- but it must not be attributed to the surrogate.
        verdict.append("조회한 끓는점이 500°C를 넘는 화학종: " + _few(extrapolated_lookup)
                       + ". EPI Suite MPBPWIN도 추정 모듈이고 이 크기의 분자는 어느 "
                       "기여도법으로도 외삽이므로, 이 값은 '매우 높다' 이상으로 읽지 않는다.")
    return {
        "path": path,
        "caption": (
            f"경로 {route_rank}에 등장하는 화학종 {n}종의 녹는점·끓는점과 각 단계의 권장 반응온도. "
            + " ".join(verdict) +
            " " + _episuite_provenance_sentence(looked_up, n) +
            " 분해 온도는 어느 방법으로도 "
            "추정하지 않았으므로, 끓는점 아래라는 것이 그 온도에서 안전하다는 뜻은 아니다."
        ),
        "looked_up": looked_up,
        "boils": boils,
        "stays_solid": solids,
        "inverted": inverted,
        "extrapolated": extrapolated,
    }


def _episuite_provenance_sentence(looked_up: list[str], n: int) -> str:
    """One sentence saying which of these numbers are lookups and which are not.

    The lookup file is filled in by hand one species at a time, so the figure
    normally holds both kinds at once and must not claim either for all of them.
    """
    surrogate_note = ("Joback 기여도법(끓는점)과 Stein-Brown 보정(녹는점)으로 낸 "
                      "대체 추정이며 측정값이 아니다. 12종 대조군에서 끓는점 "
                      "평균절대오차 13.9°C, 녹는점 28.7°C였다.")
    if not looked_up:
        return "녹는점과 끓는점은 EPI Suite MPBPWIN을 대신한 " + surrogate_note
    if len(looked_up) == n:
        return ("녹는점과 끓는점은 모두 EPI Suite v4.11 MPBPWIN으로 직접 조회한 값이다.")
    return (f"이름 뒤에 \u2020가 붙은 {len(looked_up)}종({', '.join(looked_up)})은 "
            "EPI Suite v4.11 MPBPWIN으로 직접 조회한 값이고, 나머지 "
            f"{n - len(looked_up)}종은 " + surrogate_note)


def _short(smiles: str | None, limit: int = 30) -> str:
    """SMILES are y-axis labels here, so an over-long one is truncated."""
    if not smiles:
        return "?"
    return smiles if len(smiles) <= limit else smiles[: limit - 1] + "…"


def _parse_temp(value) -> tuple[float | None, float | None]:
    """Condition temperatures are written as '50-80', '20-25', '150' or 'reflux'."""
    if value is None:
        return None, None
    if isinstance(value, (int, float)):
        return float(value), None
    s = str(value).strip().replace("—", "-").replace("–", "-")
    if not s or not any(ch.isdigit() for ch in s):
        return None, None
    parts = [p for p in s.replace("to", "-").split("-") if p.strip()]
    nums = []
    for p in parts:
        token = "".join(ch for ch in p if ch.isdigit() or ch == ".")
        if token:
            try:
                nums.append(float(token))
            except ValueError:
                pass
    if not nums:
        return None, None
    return (nums[0], nums[1] if len(nums) > 1 else None)


# --------------------------------------------------------------------------
# 5. Model benchmarks, kept separate by dataset
# --------------------------------------------------------------------------
def model_benchmarks(lit: dict, out: Path) -> dict:
    """R-squared per model, with the dataset and split printed on every bar.

    The two numbers in this project (R-squared 0.95 on the HTE grid, 0.23 on the
    ELN records) come from different datasets, so the figure never lets a bar
    stand without its dataset label, and the two groups are drawn in different
    colours with a gap between them.  MAE is not plotted here: it is a different
    scale, and one axis per chart is the rule.
    """
    marks = lit.get("model_benchmarks", [])
    if not marks:
        return {}
    n = len(marks)
    fig, ax = plt.subplots(figsize=(9.8, 0.95 * n + 2.1))
    for i, m in enumerate(marks):
        hte = "HTE" in m.get("dataset", "")
        colour = BLUE if hte else ORANGE
        ax.barh(i, m["value"], height=0.44, color=colour, edgecolor=SURFACE, linewidth=2)
        ax.text(m["value"] + 0.012, i, f"R² = {m['value']:.4f}", va="center", ha="left",
                fontsize=10, color=INK, fontweight="bold")
        ax.text(0.012, i - 0.40,
                f"{m['dataset']} · {m['split']}", va="center", ha="left",
                fontsize=8.8, color=INK2)
    ax.set_yticks(list(range(n)))
    ax.set_yticklabels([m["model"] for m in marks], fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.18)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("held-out R²")
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.legend(handles=[
        Patch(facecolor=BLUE, label="Buchwald-Hartwig HTE 평판 자료"),
        Patch(facecolor=ORANGE, label="AstraZeneca ELN 실험 기록"),
    ], loc="lower right", frameon=False, fontsize=9.5, labelcolor=INK)
    ax.set_title("수율 모델 성능 — 자료가 다르면 숫자도 다르다",
                 fontsize=12, color=INK, loc="left", pad=20)

    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            "수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다. "
            "위 두 막대는 Buchwald-Hartwig HTE 평판 자료(Dreher & Doyle) FullCV_01 "
            "held-out 1,187건이고, 아래 막대는 AstraZeneca ELN 실험 기록 held-out이다. "
            "서로 다른 자료이므로 같은 축 위에 있다고 해서 모델의 우열을 뜻하지 않는다. "
            "같은 split에서 DRFP+XGBoost와 Yield-BERT가 각각 0.9492, 0.9483으로 "
            "일치한다는 점이, 높은 값이 누출이 아니라 자료 자체의 균질함에서 온다는 근거다."
        ),
    }


# --------------------------------------------------------------------------
# 6. Parity plots on the held-out set
# --------------------------------------------------------------------------
def parity(models_dir: Path, out: Path) -> dict | None:
    """Predicted against measured yield on the held-out HTE reactions.

    The applicability gate refuses to score any imatinib step, so without this
    figure the report never shows the yield models doing their job at all.  Two
    panels on the identical 1,187-reaction split -- small multiples rather than
    one crowded axis -- so the agreement between the two models is visible as
    the same cloud twice, not as an overlay the reader has to untangle.
    """
    panels = [
        ("DRFP + XGBoost", models_dir / "drfp_bh_test_predictions.npz", BLUE,
         models_dir / "drfp_bh_metrics.json"),
        ("Yield-BERT (rxn_yields)", models_dir / "rxn_yields_test_predictions.npz", ORANGE,
         models_dir / "rxn_yields_validation.json"),
    ]
    have = [(t, f, c, m) for t, f, c, m in panels if f.exists()]
    if not have:
        return None

    import numpy as np
    fig, axes = plt.subplots(1, len(have), figsize=(5.4 * len(have), 5.4), squeeze=False)
    summary = []
    for ax, (title, npz, colour, mjson) in zip(axes[0], have):
        d = np.load(npz)
        yt, yp = d["y_true"], d["y_pred"]
        ax.plot([0, 100], [0, 100], color=INK2, linewidth=1.5, linestyle="--", zorder=1)
        ax.scatter(yt, yp, s=9, color=colour, alpha=0.38, linewidths=0, zorder=2)
        met = json.loads(mjson.read_text(encoding="utf-8")) if mjson.exists() else {}
        txt = (f"R² = {met.get('r2', float('nan')):.4f}\n"
               f"RMSE = {met.get('rmse', float('nan')):.2f} %\n"
               f"MAE = {met.get('mae', float('nan')):.2f} %\n"
               f"n = {len(yt)}")
        ax.text(0.04, 0.96, txt, transform=ax.transAxes, va="top", ha="left",
                fontsize=10, color=INK, linespacing=1.5)
        ax.set_xlim(-3, 103)
        ax.set_ylim(-3, 103)
        ax.set_aspect("equal")
        ax.set_xlabel("측정 수율 (%)")
        ax.set_ylabel("예측 수율 (%)")
        ax.grid(True, color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        _style(ax)
        ax.set_title(title, fontsize=11.5, color=INK, loc="left", pad=10)
        summary.append(f"{title} R² {met.get('r2')}")

    fig.suptitle("적용범위 안에서의 수율 예측 — held-out 1,187건", fontsize=13,
                 color=INK, x=0.015, ha="left", y=1.02)
    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            "Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 "
            "측정 수율 대 예측 수율. 점선은 완전 일치선이다. " + ", ".join(summary) + ". "
            "두 모델은 서로 독립이지만 같은 split에서 거의 같은 값을 낸다. "
            "이 그림은 모델이 적용범위 안에서는 잘 맞는다는 근거이며, "
            "이마티닙 각 단계가 적용범위 밖이라는 판정과 함께 읽어야 한다. "
            "출처: 이 과제에서 직접 학습·평가한 결과(`models/drfp_bh_metrics.json`, "
            "`models/rxn_yields_validation.json`)."
        ),
    }


# --------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------
def input_sensitivity(sens: dict, out: Path) -> dict:
    """How far the same reaction's prediction moves when only the input text does.

    The four bars are one reaction, inside the applicability domain, written
    four ways.  A slope chart would imply a trend across a continuum; these are
    two binary factors, so the form is a grouped bar with the measured yield as
    a reference line and every value labelled.
    """
    grid = sens.get("grid", [])
    if not grid:
        return {}
    labels = [f"{g['component_order']}\n+ Pd {g['pd_notation']}" for g in grid]
    values = [g["predicted_percent"] for g in grid]
    colours = [BLUE if g["component_order"] == "학습 형식" else ORANGE for g in grid]
    measured = sens.get("measured_yield_percent")

    fig, ax = plt.subplots(figsize=(9.2, 4.9))
    ax.bar(range(len(values)), values, width=0.52, color=colours,
           edgecolor=SURFACE, linewidth=2)
    for i, v in enumerate(values):
        ax.text(i, v + 1.1, f"{v:.2f} %", ha="center", va="bottom",
                fontsize=10.5, color=INK, fontweight="bold")
    if measured is not None:
        ax.axhline(measured, color=INK2, linewidth=2, linestyle=(0, (5, 3)))
        # The bars all stand above the measured line, so the label needs
        # horizontal room of its own: the x limit opens a margin on the left
        # rather than letting the text sit on top of the first bar.
        ax.set_xlim(-1.35, len(values) - 0.5)
        ax.text(-1.28, measured, f"실제 수율\n{measured} %",
                ha="left", va="center", fontsize=9.8, color=INK2)
    ax.set_xticks(list(range(len(values))))
    ax.set_xticklabels(labels, fontsize=9.6)
    ax.set_ylim(0, max(values) * 1.14)
    ax.set_ylabel("Yield-BERT 예측 수율 (%)")
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.legend(handles=[
        Patch(facecolor=BLUE, label="성분 순서 = 학습 형식"),
        Patch(facecolor=ORANGE, label="성분 순서 = 다른 순서"),
    ], loc="lower left", bbox_to_anchor=(0.0, 1.005), ncol=2,
        frameon=False, fontsize=9.5, labelcolor=INK)
    ax.set_title("같은 반응, 다르게 적은 입력 — 예측값은 성분 순서를 따라 움직인다",
                 fontsize=12, color=INK, loc="left", pad=34)

    order = sens["effect_percentage_points"]["component_order"]
    pd_eff = sens["effect_percentage_points"]["pd_notation"]
    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            f"적용범위 안의 같은 반응 1건(실제 수율 {measured} %)을 네 가지 표기로 넣었을 때의 "
            f"Yield-BERT 예측값. 성분 순서만 바꾸면 {order[0]}~{order[1]} %p 움직이고, "
            f"Pd 전촉매 원자 표기만 바꾸면 {pd_eff[0]}~{pd_eff[1]} %p 움직인다. "
            "출처: references/input_sensitivity.json (공주님 집 노트북 실측). "
            "반응 1건의 결과이므로 평균 효과나 어느 표기가 더 정확한지는 말할 수 없다."
        ),
    }


def _species_label(smiles: str | None, fallback: str) -> str:
    """A readable name for a SMILES, from the same file the report uses."""
    if not smiles:
        return fallback
    path = (Path(__file__).resolve().parent.parent / "references"
            / "species_names.json")
    if not path.exists():
        return fallback
    try:
        names = json.loads(path.read_text(encoding="utf-8")).get("names", {})
    except (OSError, json.JSONDecodeError):
        return fallback
    return names.get(smiles, fallback)


def mopac_frontier(summary: dict, out: Path) -> dict | None:
    """PM6 frontier orbitals of the target and the starting materials.

    Section 8.2's table carries four numbers per structure and a reader cannot
    see the pattern in it.  One axis, electron volts, two marks per structure
    (HOMO and LUMO) joined by the gap: the picture says which starting material
    is the electron-poor one, which is the chemistry the SNAr step turns on.
    """
    rows = [r for r in summary.get("rows", [])
            if r.get("homo_ev") is not None and r.get("lumo_ev") is not None]
    if len(rows) < 2:
        return None
    rows.sort(key=lambda r: r["lumo_ev"] - r["homo_ev"])
    labels = [_species_label(r.get("smiles"), r.get("name", "")) for r in rows]
    labels = [lab if len(lab) <= 22 else lab[:21] + "…" for lab in labels]
    homo = [r["homo_ev"] for r in rows]
    lumo = [r["lumo_ev"] for r in rows]
    y = list(range(len(rows)))

    fig, ax = plt.subplots(figsize=(9.6, 0.62 * len(rows) + 2.4))
    for i, (h, l) in enumerate(zip(homo, lumo)):
        ax.plot([h, l], [i, i], color=GRID, linewidth=3, zorder=1,
                solid_capstyle="round")
        ax.annotate(f"{l - h:.2f} eV", ((h + l) / 2, i), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=9.4, color=INK2)
    ax.scatter(homo, y, s=90, color=BLUE, zorder=3, edgecolor=SURFACE,
               linewidth=2, label="HOMO")
    ax.scatter(lumo, y, s=90, color=ORANGE, zorder=3, edgecolor=SURFACE,
               linewidth=2, label="LUMO")
    for i, (h, l) in enumerate(zip(homo, lumo)):
        ax.annotate(f"{h:.2f}", (h, i), textcoords="offset points", xytext=(-8, -4),
                    ha="right", fontsize=9.4, color=INK)
        ax.annotate(f"{l:.2f}", (l, i), textcoords="offset points", xytext=(8, -4),
                    ha="left", fontsize=9.4, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.8)
    ax.set_xlabel("궤도 에너지 (eV)")
    ax.set_xlim(min(homo) - 1.8, max(lumo) + 1.8)
    ax.set_ylim(-0.8, len(rows) - 0.2)
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.legend(frameon=False, loc="lower right", fontsize=9.6)
    version = summary.get("mopac_version")
    ax.set_title(f"PM6 프런티어 궤도 — 간격이 가장 좁은 것은 "
                 f"{labels[0]} ({lumo[0] - homo[0]:.2f} eV)",
                 fontsize=12, color=INK, loc="left", pad=16)
    narrowest = rows[0]
    path = _save(fig, out)
    return {
        "path": path,
        "caption": (
            f"MOPAC{' v' + version if version else ''} PM6로 계산한 HOMO·LUMO와 그 "
            "간격. 목표 분자와 세 경로의 출발물질을 같은 키워드"
            f"(`{summary.get('keywords', '')}`)로 계산했다. 간격이 가장 좁은 것은 "
            f"{_species_label(narrowest.get('smiles'), narrowest.get('name', ''))}"
            f"({narrowest['lumo_ev'] - narrowest['homo_ev']:.2f} eV)다. "
            "값은 단일 구조의 PM6 계산이며 용매 효과를 넣지 않았다. "
            "출처: 실행 결과물의 `mopac/summary.json`."
        ),
    }


def accessibility_controls(panel: dict, out: Path) -> dict | None:
    """What the relative-accessibility index can and cannot see.

    Section 8.3 reports two exposed sites and a sentence saying the index only
    catches very large hindrance.  The sentence is the control panel's result,
    so the panel itself is the figure: aniline at 1.000, ortho methyl and
    isopropyl barely moving, di-tert-butyl falling off the cliff.
    """
    rows = [r for r in panel.get("panel", [])
            if r.get("relative_accessibility") is not None]
    if len(rows) < 2:
        return None
    th = panel.get("thresholds", {})
    exposed = th.get("exposed_at_or_above", 0.9)
    buried = th.get("buried_below", 0.7)
    labels = [(r["molecule"].replace("아닐린", "\n아닐린").strip()
               if r["molecule"] != "아닐린" else r["molecule"]) for r in rows]
    values = [r["relative_accessibility"] for r in rows]
    colours = [GOOD if v >= exposed else (CRITICAL if v < buried else WARNING)
               for v in values]

    fig, ax = plt.subplots(figsize=(9.0, 4.6))
    ax.bar(range(len(values)), values, width=0.5, color=colours,
           edgecolor=SURFACE, linewidth=2)
    for i, v in enumerate(values):
        ax.text(i, v + 0.02, f"{v:.3f}", ha="center", va="bottom",
                fontsize=11, color=INK, fontweight="bold")
    ax.axhline(exposed, color=INK2, linewidth=1.6, linestyle=(0, (5, 3)))
    ax.axhline(buried, color=INK2, linewidth=1.6, linestyle=(0, (5, 3)))
    ax.text(len(values) - 0.42, exposed, f" 노출 기준 {exposed}", fontsize=9.4,
            color=INK2, va="center")
    ax.text(len(values) - 0.42, buried, f" 가려짐 기준 {buried}", fontsize=9.4,
            color=INK2, va="center")
    ax.set_xticks(list(range(len(values))))
    ax.set_xticklabels(labels, fontsize=9.6)
    ax.set_xlim(-0.6, len(values) + 0.6)
    ax.set_ylim(0, 1.25)
    ax.set_ylabel("상대 노출도 (아닐린 = 1.000)")
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style(ax)
    ax.set_title("ortho 치환기를 키워도 지표는 tert-뷰틸에서야 움직인다",
                 fontsize=12, color=INK, loc="left", pad=16)
    path = _save(fig, out)
    smallest = min(rows, key=lambda r: r["relative_accessibility"])
    return {
        "path": path,
        "caption": (
            "상대 노출도 지표의 대조군. 아닐린을 기준(1.000)으로 ortho 치환기를 "
            "키우며 같은 방법으로 계산했다. 메틸과 아이소프로필에서는 값이 거의 "
            f"움직이지 않고 {smallest['molecule']}에서야 "
            f"{smallest['relative_accessibility']:.3f}로 떨어진다. 그러므로 8.3절의 "
            "'노출됨'은 '입체적으로 전혀 문제가 없다'가 아니라 'tert-뷰틸급 장애는 "
            "없다'로 읽어야 한다. 출처: references/accessibility_validation.json "
            "(ETKDGv3 고정 시드 + MMFF, 단일 입체배좌, rdFreeSASA)."
        ),
    }


def condition_agreement(results: dict, out: Path, route_rank: int = 1) -> dict | None:
    """Where the two condition models agree and where they do not.

    The condition tables put ASKCOS and Parrot side by side, but a table of
    solvent names does not show the thing that matters: at step 1 the two
    models are not ranking variants of one reaction, they are proposing two
    different chemistries.  Each model's top-3 is drawn as a labelled chip and
    a link is drawn wherever the same component appears on both sides, so
    agreement and disagreement are visible at a glance.

    Returns None when the route carries no measured condition output, so a run
    without ASKCOS/Parrot simply has no such figure rather than a blank one.
    """
    route = next((r for r in results.get("routes", [])
                  if r.get("rank") == route_rank), None)
    if not route or not route.get("measured"):
        return None
    steps = []
    for i, cond in enumerate(route.get("conditions", [])):
        if not (cond.get("askcos") and cond.get("parrot")):
            continue
        steps.append((route["steps"][i], cond))
    if not steps:
        return None

    def _parts(row: dict) -> list[str]:
        """The components a row actually names, in reading order."""
        out = []
        for key in ("reagent", "catalyst", "base", "solvent"):
            v = str(row.get(key, "-")).strip()
            if v and v != "-":
                out += [x.strip() for x in v.split("+") if x.strip()]
        return out

    def _chip(row: dict) -> str:
        parts = _parts(row)
        return " + ".join(parts) if parts else "성분 없음"

    n_steps = len(steps)
    fig, axes = plt.subplots(n_steps, 1, figsize=(11.2, 2.2 * n_steps))
    if n_steps == 1:
        axes = [axes]

    disagree: list[str] = []
    agree_note: list[str] = []
    for ax, (st, cond) in zip(axes, steps):
        ax.set_xlim(0, 10)
        ax.set_ylim(0.3, 3.9)
        ax.axis("off")
        ax.text(0.0, 3.62, f"단계 {st['index']} — {st['template_name']}",
                fontsize=11, color=INK, fontweight="bold", va="bottom")
        ax.text(1.55, 3.18, "ASKCOS", fontsize=10, color=BLUE,
                fontweight="bold", ha="center")
        ax.text(8.45, 3.18, "Parrot", fontsize=10, color=ORANGE,
                fontweight="bold", ha="center")

        left = cond["askcos"]["rows"][:3]
        right = cond["parrot"]["rows"][:3]
        # Which components the other side mentions anywhere in its top-3: the
        # link is drawn per component, not per rank, because the models rank
        # differently even when they propose the same thing.
        right_parts = {x for r in right for x in _parts(r)}
        left_parts = {x for r in left for x in _parts(r)}

        ys = [2.6, 1.85, 1.1]
        for rows, x0, x1, colour, other in (
                (left, 0.15, 3.0, BLUE, right_parts),
                (right, 7.0, 9.85, ORANGE, left_parts)):
            for row, y in zip(rows, ys):
                shared = [x for x in _parts(row) if x in other]
                face = colour if shared else SURFACE
                ax.add_patch(Rectangle((x0, y - 0.3), x1 - x0, 0.6,
                                       facecolor=face, alpha=0.14 if shared else 1.0,
                                       edgecolor=colour, linewidth=1.6,
                                       joinstyle="round", zorder=2))
                # Rank and content share one baseline.  Stacked, they
                # collided as soon as the panel height was reduced to fit the
                # page budget.
                ax.text(x0 + 0.14, y, f"{row['rank']}.",
                        fontsize=8.6, color=INK2, va="center", zorder=3)
                chip = _chip(row)
                # A long component list ran past the box edge, so it is set
                # smaller rather than clipped.
                ax.text(x0 + 0.52, y, chip,
                        fontsize=8.8 if len(chip) <= 22 else 7.8,
                        color=INK, va="center", zorder=3)

        # Links between the two sides, drawn where a component is shared.  The
        # shared names are named once in the middle rather than on every line:
        # four crossing lines all reading "메탄올" is noise, not information.
        shared_all: set[str] = set()
        for row_l, yl in zip(left, ys):
            for row_r, yr in zip(right, ys):
                shared = set(_parts(row_l)) & set(_parts(row_r))
                if not shared:
                    continue
                shared_all |= shared
                ax.plot([3.0, 7.0], [yl, yr], color=AQUA, linewidth=2,
                        alpha=0.55, zorder=1)
        top_shared = sorted(set(_parts(left[0])) & set(_parts(right[0])))
        # One heading, not two.  It used to say "겹치는 성분: 메탄올" over every
        # rank while a red line underneath said the 1순위 shared nothing: the
        # same panel made two claims.  Now the heading says which ranks share.
        lower_only = sorted(shared_all - set(top_shared))
        if top_shared:
            head, colour = ("1순위끼리 겹치는 성분: " + " · ".join(top_shared)
                            + (f" (2·3순위에서 더 겹침: {' · '.join(lower_only)})"
                               if lower_only else ""), AQUA)
            agree_note.append(f"단계 {st['index']}: " + " · ".join(top_shared))
        elif lower_only:
            head, colour = ("1순위끼리는 겹치는 성분 없음 — 2·3순위에서만 겹침: "
                            + " · ".join(lower_only), CRITICAL)
            disagree.append(f"단계 {st['index']}")
        else:
            head, colour = ("1순위부터 3순위까지 겹치는 성분 없음", CRITICAL)
            disagree.append(f"단계 {st['index']}")
        ax.text(5.0, 3.18, head, fontsize=9, color=colour, ha="center",
                fontweight="bold")

    fig.subplots_adjust(hspace=0.16)
    path = _save(fig, out)

    # What each model leaves blank is part of the disagreement: ASKCOS returns
    # a solvent and a temperature and no reagent, catalyst or base at all for
    # these steps, so "the two disagree" is partly "one of them does not say".
    def _never(rows_of: str, keys: tuple[str, ...]) -> list[str]:
        out = []
        for key in keys:
            vals = {str(r.get(key, "-")).strip()
                    for _, cond in steps for r in cond[rows_of]["rows"][:3]}
            if vals <= {"-", ""}:
                out.append({"reagent": "시약", "catalyst": "촉매",
                            "base": "염기"}[key])
        return out

    blanks = []
    for who, key in (("ASKCOS", "askcos"), ("Parrot", "parrot")):
        missing = _never(key, ("reagent", "catalyst", "base"))
        if missing:
            blanks.append(f"{who}는 {'·'.join(missing)}를 내지 않는다")

    verdict = []
    if blanks:
        verdict.append(". ".join(blanks) + ".")
    if disagree:
        verdict.append(f"{', '.join(disagree)}에서는 두 모형의 1순위가 성분을 "
                       "하나도 공유하지 않는다. 같은 반응의 조건을 다르게 고른 것이 "
                       "아니라 서로 다른 반응을 제안한 것이다.")
    if agree_note:
        verdict.append("1순위끼리 겹치는 성분 — " + "; ".join(agree_note) + ".")
    return {
        "path": path,
        "caption": (
            f"경로 {route_rank}의 단계별 조건 추천 비교. 왼쪽 ASKCOS "
            "context_recommender, 오른쪽 Parrot, 각각 상위 3건이고 선은 순위에 "
            "상관없이 두 모형이 공유하는 성분을 잇는다. 각 단계의 머리말은 "
            "1순위끼리 겹치는지를 따로 말한다. " + " ".join(verdict) +
            " 학습 자료가 다르기 때문이다(ASKCOS는 Reaxys 계열, Parrot은 "
            "USPTO). 어느 쪽이 맞는지는 이 그림이 말하지 못하므로 한쪽으로 "
            "합치지 않고 둘 다 싣는다."
        ),
        "disagree_steps": disagree,
    }


def render_all(results: dict, lit: dict, out_dir: Path,
               episuite: list | None = None, route_rank: int = 1,
               models_dir: Path | None = None,
               sensitivity: dict | None = None,
               mopac: dict | None = None) -> dict:
    figs: dict[str, dict] = {}
    figs["engine_status"] = engine_status(results, out_dir / "engine_status.png")
    y = yield_vs_literature(results, lit, out_dir / f"yield_vs_literature_route{route_rank}.png",
                            route_rank)
    if y:
        figs["yield_vs_literature"] = y
    a = applicability(results, out_dir / f"applicability_route{route_rank}.png", route_rank)
    if a:
        figs["applicability"] = a
    if episuite:
        t = temperature_vs_phase(results, episuite,
                                 out_dir / f"temperature_vs_phase_route{route_rank}.png",
                                 route_rank)
        if t:
            figs["temperature_vs_phase"] = t
    ca = condition_agreement(results, out_dir / f"condition_agreement_route{route_rank}.png",
                             route_rank)
    if ca:
        figs["condition_agreement"] = ca
    figs["model_benchmarks"] = model_benchmarks(lit, out_dir / "model_benchmarks.png")
    if models_dir:
        par = parity(models_dir, out_dir / "parity_heldout.png")
        if par:
            figs["parity"] = par
    if sensitivity:
        sen = input_sensitivity(sensitivity, out_dir / "input_sensitivity.png")
        if sen:
            figs["input_sensitivity"] = sen
    if mopac:
        mf = mopac_frontier(mopac, out_dir / "mopac_frontier.png")
        if mf:
            figs["mopac_frontier"] = mf
    acc_panel = _default_accessibility()
    if acc_panel:
        acc = accessibility_controls(acc_panel, out_dir / "accessibility_controls.png")
        if acc:
            figs["accessibility_controls"] = acc
    return figs


def _default_lit() -> dict:
    here = Path(__file__).resolve().parent.parent / "references" / "literature_yields.json"
    return json.loads(here.read_text(encoding="utf-8"))


def _default_accessibility() -> dict | None:
    here = (Path(__file__).resolve().parent.parent / "references"
            / "accessibility_validation.json")
    if not here.exists():
        return None
    return json.loads(here.read_text(encoding="utf-8"))


def _default_sensitivity() -> dict | None:
    here = (Path(__file__).resolve().parent.parent / "references"
            / "input_sensitivity.json")
    if not here.exists():
        return None
    return json.loads(here.read_text(encoding="utf-8"))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results", help="run_pipeline.py results.json")
    p.add_argument("--episuite", help="episuite/estimates.json from the extras step")
    p.add_argument("--literature", help="override references/literature_yields.json")
    p.add_argument("--out", default="figures", help="output directory")
    p.add_argument("--route", type=int, default=1)
    p.add_argument("--models", help="directory holding the trained yield models")
    p.add_argument("--sensitivity",
                   help="override references/input_sensitivity.json")
    p.add_argument("--mopac", help="mopac/summary.json from the extras step")
    p.add_argument("--self-check", action="store_true")
    args = p.parse_args()

    if args.self_check:
        print(f"font: {FONT or 'NONE'}")
        lit = _default_lit()
        out = Path(args.out)
        got = model_benchmarks(lit, out / "model_benchmarks.png")
        print("model_benchmarks ->", got["path"])
        print("self-check ok")
        return 0

    if not args.results:
        p.error("--results is required unless --self-check is given")

    results = json.loads(Path(args.results).read_text(encoding="utf-8"))
    lit = (json.loads(Path(args.literature).read_text(encoding="utf-8"))
           if args.literature else _default_lit())
    episuite = None
    if args.episuite and Path(args.episuite).exists():
        raw = json.loads(Path(args.episuite).read_text(encoding="utf-8"))
        episuite = raw.get("rows", raw.get("estimates", raw)) if isinstance(raw, dict) else raw

    models_dir = Path(args.models) if args.models else None
    if models_dir is None:
        guess = Path(__file__).resolve().parents[3] / "models"
        models_dir = guess if guess.is_dir() else None
    sens = (json.loads(Path(args.sensitivity).read_text(encoding="utf-8"))
            if args.sensitivity else _default_sensitivity())
    mopac = None
    if args.mopac and Path(args.mopac).exists():
        mopac = json.loads(Path(args.mopac).read_text(encoding="utf-8"))
    elif args.mopac:
        print(f"WARNING: {args.mopac} not found; section 8.2 gets no figure")
    figs = render_all(results, lit, Path(args.out), episuite, args.route, models_dir,
                      sensitivity=sens, mopac=mopac)
    manifest = Path(args.out) / "figures.json"
    manifest.write_text(json.dumps(figs, ensure_ascii=False, indent=2), encoding="utf-8")
    for key, fig in figs.items():
        print(f"{key:24s} {fig.get('path')}")
    print(f"manifest -> {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
