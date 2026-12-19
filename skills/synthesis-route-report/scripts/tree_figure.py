"""Tree-style route figure: target on top, precursors below.

The target sits at the top of the canvas. Under it, joined by a downward
bracket, are the precursors of the final step. Each precursor that is itself
made in an earlier step expands the same way, so the picture reads as a
retrosynthesis tree rather than a list of equations. Conditions and the
predicted yield are written beside the bracket of each step.

Pure PIL on top of RDKit's molecule renderer; no graphviz, no LaTeX, nothing
that has to be installed outside pip.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

from PIL import Image, ImageDraw, ImageFont
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem
from rdkit.Chem.Draw import rdMolDraw2D

RDLogger.DisableLog("rdApp.*")

MOL_W, MOL_H = 300, 230
H_GAP = 34
# Room for the condition text, which is now set at print-readable size and
# can run to three lines.
V_GAP = 210
MARGIN = 40
LABEL_COLOUR = (25, 25, 25)
ARROW_COLOUR = (70, 70, 70)
STOCK_COLOUR = (21, 115, 71)

_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _font(size: int) -> ImageFont.FreeTypeFont:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:  # noqa: BLE001
                continue
    return ImageFont.load_default()


def _mol_image(smiles: str, highlight: bool = False) -> Image.Image:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        img = Image.new("RGB", (MOL_W, MOL_H), "white")
        ImageDraw.Draw(img).text((8, MOL_H // 2), "unparseable", font=_font(14), fill="red")
        return img
    AllChem.Compute2DCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DCairo(MOL_W, MOL_H)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = True
    if highlight:
        opts.setBackgroundColour((0.96, 0.99, 0.96))
    rdMolDraw2D.PrepareAndDrawMolecule(drawer, mol)
    drawer.FinishDrawing()
    import io

    return Image.open(io.BytesIO(drawer.GetDrawingText())).convert("RGB")


@dataclass
class Node:
    smiles: str
    step: dict[str, Any] | None = None       # the step that makes this molecule
    children: list["Node"] = field(default_factory=list)
    label: str = ""                           # condition / yield text for that step
    is_stock: bool = False
    width: int = 0
    x: int = 0
    y: int = 0


def build_tree(route: dict[str, Any], labels: list[str]) -> Node:
    """Turn the flat step list into a tree rooted at the target."""
    by_product: dict[str, tuple[dict[str, Any], str]] = {}
    for i, step in enumerate(route["steps"]):
        by_product[step["product"]] = (step, labels[i] if i < len(labels) else "")

    stock = set(route.get("starting_materials", []))

    def expand(smiles: str, depth: int = 0) -> Node:
        if smiles in by_product and depth < 12:
            step, label = by_product[smiles]
            node = Node(smiles=smiles, step=step, label=label)
            node.children = [expand(r, depth + 1) for r in step["reactants"]]
            return node
        return Node(smiles=smiles, is_stock=smiles in stock or True)

    return expand(route["target"])


def _measure(node: Node) -> int:
    if not node.children:
        node.width = MOL_W
    else:
        node.width = max(
            MOL_W,
            sum(_measure(c) for c in node.children) + H_GAP * (len(node.children) - 1),
        )
    return node.width


def _place(node: Node, left: int, top: int) -> None:
    node.x = left + (node.width - MOL_W) // 2
    node.y = top
    if not node.children:
        return
    total = sum(c.width for c in node.children) + H_GAP * (len(node.children) - 1)
    cursor = left + (node.width - total) // 2
    child_top = top + MOL_H + V_GAP
    for child in node.children:
        _place(child, cursor, child_top)
        cursor += child.width + H_GAP


def _collect(node: Node, out: list[Node]) -> None:
    out.append(node)
    for c in node.children:
        _collect(c, out)


def _wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for w in words:
        trial = f"{current} {w}".strip()
        if font.getlength(trial) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines[:4]


def draw_tree(route: dict[str, Any], path: str, labels: list[str] | None = None,
              title: str = "") -> str:
    labels = labels or ["" for _ in route["steps"]]
    root = build_tree(route, labels)
    _measure(root)
    _place(root, MARGIN, MARGIN + (46 if title else 0))

    nodes: list[Node] = []
    _collect(root, nodes)
    width = max(n.x + MOL_W for n in nodes) + MARGIN
    height = max(n.y + MOL_H for n in nodes) + MARGIN

    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    # The tree is printed at about 55 % of its pixel width, so 15 px text came
    # out smaller than the body type.  These sizes read at print scale.
    f_label = _font(21)
    f_small = _font(19)
    f_title = _font(27)
    line_step = 26

    if title:
        draw.text((MARGIN, MARGIN // 2), title, font=f_title, fill=LABEL_COLOUR)

    # edges first, so the molecule tiles sit on top of them
    labels: list[tuple[Node, int, int, int]] = []
    for node in nodes:
        if not node.children:
            continue
        parent_bottom = (node.x + MOL_W // 2, node.y + MOL_H)
        bar_y = node.y + MOL_H + V_GAP // 2
        draw.line([parent_bottom, (parent_bottom[0], bar_y)], fill=ARROW_COLOUR, width=3)
        xs = [c.x + MOL_W // 2 for c in node.children]
        draw.line([(min(xs), bar_y), (max(xs), bar_y)], fill=ARROW_COLOUR, width=3)
        for c in node.children:
            cx = c.x + MOL_W // 2
            draw.line([(cx, bar_y), (cx, c.y)], fill=ARROW_COLOUR, width=3)
            # arrowhead pointing down into the precursor
            draw.polygon(
                [(cx - 7, c.y - 12), (cx + 7, c.y - 12), (cx, c.y - 1)],
                fill=ARROW_COLOUR,
            )
        if node.label:
            labels.append((node, bar_y, min(xs), max(xs)))

    for node in nodes:
        tile = _mol_image(node.smiles, highlight=not node.children)
        canvas.paste(tile, (node.x, node.y))
        draw.rectangle(
            [node.x, node.y, node.x + MOL_W - 1, node.y + MOL_H - 1],
            outline=(205, 205, 205), width=1,
        )
        if not node.children:
            draw.text((node.x + 6, node.y + MOL_H - 26), "출발물질",
                      font=f_small, fill=STOCK_COLOUR)

    # Condition text last: the tiles are opaque, so a label drawn before them
    # disappeared under the molecule above it.
    for node, bar_y, x_min, x_max in labels:
        box_left = max(MARGIN, x_min - 10)
        box_width = max(240, x_max - x_min)
        lines = _wrap(node.label, f_label, box_width)
        text_y = bar_y - 12 - len(lines) * line_step
        text_w = max(int(f_label.getlength(line)) for line in lines)
        draw.rectangle(
            [box_left - 6, text_y - 5, box_left + text_w + 6,
             text_y + len(lines) * line_step + 3],
            fill="white",
        )
        for i, line in enumerate(lines):
            draw.text((box_left, text_y + i * line_step), line,
                      font=f_label, fill=LABEL_COLOUR)

    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    canvas.save(path)
    return path


if __name__ == "__main__":  # pragma: no cover
    import sys

    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "retro"))
    import planner  # type: ignore

    res = planner.plan(
        "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1",
        max_depth=6, max_routes=1, max_expansions=15000,
    )
    route = res["routes"][0]
    labels = [
        f"{s['template_name']} / 예상수율 {70 + i * 5}%"
        for i, s in enumerate(route["steps"])
    ]
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/tree_demo.png"
    print(draw_tree(route, out, labels, title="이마티닙 역합성 트리"))
