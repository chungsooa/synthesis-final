import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from rdkit import Chem
from rdkit.Chem import Draw

for name in ["NanumGothic", "Malgun Gothic", "Noto Sans CJK KR", "DejaVu Sans"]:
    if any(name == f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break
plt.rcParams["axes.unicode_minus"] = False


def mol_image(smi, hl_smarts=""):
    mol = Chem.MolFromSmiles(smi)
    atoms = []
    if hl_smarts:
        patt = Chem.MolFromSmarts(hl_smarts)
        for match in mol.GetSubstructMatches(patt):
            atoms += list(match)
    return Draw.MolToImage(mol, size=(500, 380), highlightAtoms=atoms)


def make_figure(rxn_smiles, reactant_names, product_name, out_png, highlights=None):
    reactants, product = rxn_smiles.split(">>")
    r_smis = reactants.split(".")
    n = len(r_smis)
    highlights = highlights or [""] * (n + 1)
    cols = []
    for i, smi in enumerate(r_smis):
        cols.append(("mol", smi, reactant_names[i], highlights[i]))
        if i < n - 1:
            cols.append(("text", "+", "", ""))
    cols.append(("text", "\u2192", "", ""))
    cols.append(("mol", product, product_name, highlights[n]))
    ratios = [3 if c[0] == "mol" else 0.7 for c in cols]
    fig, axes = plt.subplots(1, len(cols), figsize=(sum(ratios) * 1.6, 3.2),
                             gridspec_kw={"width_ratios": ratios})
    for ax, (kind, content, label, hl) in zip(axes, cols):
        ax.axis("off")
        if kind == "mol":
            ax.imshow(mol_image(content, hl))
            ax.set_title(label, y=-0.12, fontsize=14, fontweight="bold")
        else:
            ax.text(0.5, 0.5, content, ha="center", va="center", fontsize=30, color="#0b6e6e")
    fig.savefig(out_png, dpi=200, bbox_inches="tight", facecolor="white")
    print("saved:", out_png)
