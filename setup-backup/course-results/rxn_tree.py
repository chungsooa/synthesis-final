import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
from rdkit import Chem
from rdkit.Chem import Draw

for _name in ["NanumGothic", "Malgun Gothic", "Noto Sans CJK KR", "DejaVu Sans"]:
    if any(_name == f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = _name
        break
plt.rcParams["axes.unicode_minus"] = False


def simplify(node):
    """AiZynthFinder 경로 트리(mol -> reaction -> mol) -> 단순 트리"""
    kids = []
    for rxn in node.get("children", []):
        for m in rxn.get("children", []):
            kids.append(simplify(m))
    return {"smiles": node["smiles"], "children": kids, "in_stock": node.get("in_stock")}


def _layout(node, depth, state, pos):
    if not node["children"]:
        y = state["next"]
        state["next"] += 1
    else:
        ys = [_layout(c, depth + 1, state, pos) for c in node["children"]]
        y = sum(ys) / len(ys)
    pos[id(node)] = (depth, y)
    return y


def _mol_img(smi, hl=""):
    mol = Chem.MolFromSmiles(smi)
    atoms = []
    if hl:
        patt = Chem.MolFromSmarts(hl)
        for m in mol.GetSubstructMatches(patt):
            atoms += list(m)
    return Draw.MolToImage(mol, size=(420, 300), highlightAtoms=atoms)


def make_tree_figure(tree, names, out_png, hl=None, edge_labels=None, mark_stock=True):
    hl = hl or {}
    edge_labels = edge_labels or {}
    pos = {}
    _layout(tree, 0, {"next": 0}, pos)
    max_depth = max(d for d, _ in pos.values())
    n_leaves = int(max(y for _, y in pos.values())) + 1
    DX, DY = 4.6, 2.6
    hw, hh = 1.4, 1.0
    fig, ax = plt.subplots(figsize=(DX * (max_depth + 1) * 0.95, DY * n_leaves * 0.95 + 0.6))

    def draw(node):
        d, y = pos[id(node)]
        x, yy = d * DX, y * DY
        img = _mol_img(node["smiles"], hl.get(node["smiles"], ""))
        ax.imshow(img, extent=(x - hw, x + hw, yy + hh, yy - hh), zorder=2, interpolation="lanczos")
        label = names.get(node["smiles"], "")
        if d > 0 and mark_stock and node.get("in_stock"):
            label += " (ZINC)" if label else "(ZINC)"
        ax.text(x, yy + hh + 0.08, label, ha="center", va="top", fontsize=13, fontweight="bold")
        if d == 0:
            ax.add_patch(FancyBboxPatch((x - hw - 0.15, yy - hh - 0.1), 2 * hw + 0.3, 2 * hh + 0.65,
                                        boxstyle="round,pad=0.02,rounding_size=0.35",
                                        fill=False, edgecolor="#0b6e6e", linewidth=2.5, zorder=3))
        if node["children"]:
            xm = x + DX / 2
            cys = [pos[id(c)][1] * DY for c in node["children"]]
            ax.plot([x + hw + 0.15, xm], [yy, yy], color="#333", lw=2, zorder=1)
            ax.plot([xm, xm], [min(cys + [yy]), max(cys + [yy])], color="#333", lw=2, zorder=1)
            for c, cy in zip(node["children"], cys):
                ax.plot([xm, x + DX - hw - 0.15], [cy, cy], color="#333", lw=2, zorder=1)
            lab = edge_labels.get(node["smiles"])
            if lab:
                ax.text(xm, min(cys + [yy]) - 0.12, lab, ha="center", va="bottom",
                        fontsize=11, color="#0b6e6e")
            for c in node["children"]:
                draw(c)

    draw(tree)
    ax.set_xlim(-hw - 0.5, DX * max_depth + hw + 0.5)
    ax.set_ylim(DY * (n_leaves - 1) + hh + 0.8, -hh - 0.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out_png, dpi=200, bbox_inches="tight", facecolor="white")
    print("saved:", out_png)
