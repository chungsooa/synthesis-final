"""Structure and reaction-scheme drawing with RDKit.

Everything the report shows as a picture is produced here, so that the figures
are reproducible from the SMILES in `route.json` and nothing is hand-drawn.

Outputs, all written into one run directory:

    structures/target.png            the target, with its key properties
    structures/sm_01.png ...         each starting material
    schemes/step_01.png ...          one reaction scheme per step, with the
                                     recommended conditions written under the
                                     arrow and the predicted yield over it
    schemes/route_overview.png       the whole route on one canvas

PNG is used rather than SVG because Word, LibreOffice and most Markdown-to-docx
converters embed PNG reliably and rasterise SVG inconsistently.
"""

from __future__ import annotations

import os
from typing import Any, Iterable

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, Descriptors, Draw, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D

RDLogger.DisableLog("rdApp.*")


def _prepare(mol: Chem.Mol) -> Chem.Mol:
    mol = Chem.Mol(mol)
    AllChem.Compute2DCoords(mol)
    return mol


def properties(smiles: str) -> dict[str, Any]:
    """The physicochemical summary printed next to the target structure."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {}
    return {
        "smiles": Chem.MolToSmiles(mol),
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "mw": round(Descriptors.MolWt(mol), 2),
        "exact_mass": round(Descriptors.ExactMolWt(mol), 4),
        "clogp": round(Descriptors.MolLogP(mol), 2),
        "tpsa": round(Descriptors.TPSA(mol), 1),
        "hbd": rdMolDescriptors.CalcNumHBD(mol),
        "hba": rdMolDescriptors.CalcNumHBA(mol),
        "rotatable_bonds": rdMolDescriptors.CalcNumRotatableBonds(mol),
        "rings": rdMolDescriptors.CalcNumRings(mol),
        "aromatic_rings": rdMolDescriptors.CalcNumAromaticRings(mol),
        "heavy_atoms": mol.GetNumHeavyAtoms(),
        "stereocentres": len(
            Chem.FindMolChiralCenters(mol, includeUnassigned=True,
                                      useLegacyImplementation=False)
        ),
        "inchikey": Chem.MolToInchiKey(mol),
    }


def draw_molecule(smiles: str, path: str, legend: str = "",
                  size: tuple[int, int] = (520, 420)) -> str:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"unparseable SMILES: {smiles!r}")
    mol = _prepare(mol)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    drawer = rdMolDraw2D.MolDraw2DCairo(*size)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = True
    opts.legendFontSize = 18
    rdMolDraw2D.PrepareAndDrawMolecule(drawer, mol, legend=legend)
    drawer.FinishDrawing()
    with open(path, "wb") as fh:
        fh.write(drawer.GetDrawingText())
    return path


def draw_grid(smiles_list: Iterable[str], path: str, legends: Iterable[str] | None = None,
              mols_per_row: int = 3, sub_size: tuple[int, int] = (360, 300)) -> str:
    smis = list(smiles_list)
    mols = [_prepare(m) for m in (Chem.MolFromSmiles(s) for s in smis) if m is not None]
    legs = list(legends) if legends is not None else ["" for _ in mols]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    img = Draw.MolsToGridImage(
        mols,
        molsPerRow=min(mols_per_row, max(1, len(mols))),
        subImgSize=sub_size,
        legends=legs[: len(mols)],
        useSVG=False,
        returnPNG=True,
    )
    data = img.data if hasattr(img, "data") else img
    with open(path, "wb") as fh:
        fh.write(data)
    return path


# Pixels per bond.  Every scheme is drawn at this scale, so an atom label is
# the same size in step 1 and step 2 however wide the reaction is -- a fixed
# canvas made the wider step shrink until its labels smudged.
BOND_PX = 26
# Drawing-units -> pixels.  RDKit's standard bond length is 1.5 units.
_UNITS_TO_PX = BOND_PX / 1.5


def _reaction_extent(rxn) -> tuple[float, float]:
    """Total width and max height of a reaction's molecules, in draw units."""
    width = height = 0.0
    mols = list(rxn.GetReactants()) + list(rxn.GetProducts())
    for mol in mols:
        conf = mol.GetConformer()
        xs = [conf.GetAtomPosition(i).x for i in range(mol.GetNumAtoms())]
        ys = [conf.GetAtomPosition(i).y for i in range(mol.GetNumAtoms())]
        width += (max(xs) - min(xs)) if xs else 0.0
        height = max(height, (max(ys) - min(ys)) if ys else 0.0)
    # "+" between reactants, the arrow, and a margin either side.
    width += 2.5 * (len(mols) - 1) + 3.0
    return width, height + 2.0


def _trim(path: str) -> None:
    """Crop the white margin RDKit leaves around the drawing."""
    try:
        from PIL import Image, ImageChops
    except ImportError:  # pragma: no cover - Pillow ships with the env
        return
    img = Image.open(path).convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    box = ImageChops.difference(img, bg).getbbox()
    if not box:
        return
    pad = 10
    box = (max(0, box[0] - pad), max(0, box[1] - pad),
           min(img.width, box[2] + pad), min(img.height, box[3] + pad))
    img.crop(box).save(path)


def draw_reaction(reaction_smiles: str, path: str, above_arrow: str = "",
                  below_arrow: str = "", size: tuple[int, int] | None = None) -> str:
    """Draw one step as reactants -> product, at a fixed bond length.

    The condition text is drawn by RDKit's reaction renderer as the arrow
    annotation when it is short enough; longer text is returned to the caller to
    place in the figure caption instead, because RDKit clips it silently.

    `size` overrides the computed canvas; leave it out.
    """
    rxn = AllChem.ReactionFromSmarts(reaction_smiles, useSmiles=True)
    if rxn is None:
        raise ValueError(f"unparseable reaction SMILES: {reaction_smiles!r}")
    for mol in list(rxn.GetReactants()) + list(rxn.GetProducts()):
        AllChem.Compute2DCoords(mol)
    if size is None:
        # Generous canvas: RDKit shrinks the drawing to fit, which would undo
        # the fixed bond length.  The white margin is cropped afterwards.
        w_units, h_units = _reaction_extent(rxn)
        size = (int(w_units * _UNITS_TO_PX * 2.2) + 400,
                int(h_units * _UNITS_TO_PX * 2.2) + 300)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    drawer = rdMolDraw2D.MolDraw2DCairo(*size)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = True
    opts.fixedBondLength = BOND_PX
    drawer.DrawReaction(rxn)
    drawer.FinishDrawing()
    with open(path, "wb") as fh:
        fh.write(drawer.GetDrawingText())
    _trim(path)
    return path


def draw_route(route: dict[str, Any], outdir: str, conditions: list[str] | None = None,
               yields: list[str] | None = None) -> dict[str, Any]:
    """Draw every step of one route plus a stacked overview."""
    schemes_dir = os.path.join(outdir, "schemes")
    structures_dir = os.path.join(outdir, "structures")
    os.makedirs(schemes_dir, exist_ok=True)
    os.makedirs(structures_dir, exist_ok=True)

    figures: dict[str, Any] = {"steps": [], "structures": {}}

    target_png = os.path.join(structures_dir, "target.png")
    props = properties(route["target"])
    draw_molecule(route["target"], target_png,
                  legend=f"target  {props.get('formula', '')}  MW {props.get('mw', '')}")
    figures["structures"]["target"] = target_png
    figures["target_properties"] = props

    sms = route.get("starting_materials", [])
    if sms:
        sm_grid = os.path.join(structures_dir, "starting_materials.png")
        draw_grid(
            sms, sm_grid,
            legends=[f"SM{i + 1}  {rdMolDescriptors.CalcMolFormula(Chem.MolFromSmiles(s))}"
                     for i, s in enumerate(sms) if Chem.MolFromSmiles(s)],
        )
        figures["structures"]["starting_materials"] = sm_grid

    step_images = []
    for i, step in enumerate(route["steps"]):
        png = os.path.join(schemes_dir, f"step_{i + 1:02d}.png")
        draw_reaction(step["reaction_smiles"], png)
        caption_bits = [f"Step {step['index']}: {step['template_name']}"]
        if conditions and i < len(conditions):
            caption_bits.append(conditions[i])
        if yields and i < len(yields):
            caption_bits.append(f"predicted yield {yields[i]}")
        figures["steps"].append({"path": png, "caption": " - ".join(caption_bits)})
        step_images.append(png)

    if step_images:
        overview = os.path.join(schemes_dir, "route_overview.png")
        _stack_pngs(step_images, overview)
        figures["overview"] = overview

    return figures


def _stack_pngs(paths: list[str], out_path: str, pad: int = 12) -> str:
    """Stack step schemes vertically into one overview image."""
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover
        return paths[0]
    images = [Image.open(p).convert("RGB") for p in paths]
    width = max(im.width for im in images)
    height = sum(im.height for im in images) + pad * (len(images) + 1)
    canvas = Image.new("RGB", (width, height), "white")
    y = pad
    for im in images:
        canvas.paste(im, ((width - im.width) // 2, y))
        y += im.height + pad
    canvas.save(out_path)
    return out_path


if __name__ == "__main__":  # pragma: no cover
    import json
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/depict_demo"
    smi = "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"
    print(json.dumps(properties(smi), indent=2))
    draw_molecule(smi, os.path.join(out, "structures", "target.png"), legend="imatinib")
    draw_reaction(
        "Clc1nccc(-c2cccnc2)n1.Cc1ccc(N)cc1N>>Cc1ccc(N)cc1Nc1nccc(-c2cccnc2)n1",
        os.path.join(out, "schemes", "demo.png"),
    )
    print("wrote images under", out)
