import os
import tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from rxn_figure import make_figure


def steps_from_tree(tree):
    """AiZynthFinder 경로 트리(JSON) -> 정방향 단계 목록 (선형 경로 기준)"""
    steps = []
    def walk(node):
        for c in node.get("children", []):
            if c["type"] == "reaction":
                steps.append(([m["smiles"] for m in c["children"]], node["smiles"]))
                for m in c["children"]:
                    walk(m)
    walk(tree)
    return steps[::-1]


def make_route_figure(steps, names, hl, out_png):
    tmp = tempfile.mkdtemp()
    imgs = []
    for i, (reactants, product) in enumerate(steps, 1):
        path = os.path.join(tmp, f"step{i}.png")
        make_figure(".".join(reactants) + ">>" + product,
                    [names.get(s, "") for s in reactants], names.get(product, ""), path,
                    [(hl[i - 1] if isinstance(hl, list) else hl).get(s, "")
                     for s in reactants + [product]])
        imgs.append(mpimg.imread(path))
    heights = [im.shape[0] for im in imgs]
    fig, axes = plt.subplots(len(imgs), 1, figsize=(12, 3.6 * len(imgs)),
                             gridspec_kw={"height_ratios": heights})
    if len(imgs) == 1:
        axes = [axes]
    for i, (ax, im) in enumerate(zip(axes, imgs), 1):
        ax.imshow(im)
        ax.axis("off")
        ax.set_title(f"단계 {i}", loc="left", fontsize=16, fontweight="bold", color="#0b6e6e")
    fig.savefig(out_png, dpi=200, bbox_inches="tight", facecolor="white")
    print("saved:", out_png)
