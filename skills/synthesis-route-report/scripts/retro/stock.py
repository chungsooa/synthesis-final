"""Building-block availability model.

AiZynthFinder ships a real stock file (a ZINC / eMolecules subset, ~17 M
molecules, distributed through Zenodo).  When that file is present it is used
directly -- set `AIZYNTH_STOCK` to its path, see `references/models.md`.

When it is absent the planner falls back to the surrogate stock implemented
here: an explicit list of ~120 very common building blocks, plus a complexity
heuristic that calls a molecule "buyable" when it is small, has few rings and
no unusual functionality.  The surrogate is *optimistic* -- it will call some
non-commercial fragments buyable -- and every route in the report is therefore
annotated with which stock model produced it.  Limitations are written up in
the report's model-limitation section.
"""

from __future__ import annotations

import os
from functools import lru_cache

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors

RDLogger.DisableLog("rdApp.*")

# ----------------------------------------------------------------------
# Explicit common building blocks (canonical SMILES added at import time)
# ----------------------------------------------------------------------
_COMMON = [
    # solvents / tiny reagents that may fall out of a disconnection
    "O", "CO", "CCO", "CC(C)O", "CC(=O)O", "O=C(O)O", "N", "CN", "CNC", "CCN",
    "C1CCNCC1", "C1CCOCC1", "ClCCl", "CS(C)=O", "CC#N", "CC(C)=O",
    # halides and simple arenes
    "Clc1ccccc1", "Brc1ccccc1", "Ic1ccccc1", "Fc1ccccc1", "c1ccccc1",
    "Cc1ccccc1", "Nc1ccccc1", "Oc1ccccc1", "O=[N+]([O-])c1ccccc1",
    "OB(O)c1ccccc1", "N#Cc1ccccc1", "O=C(O)c1ccccc1", "O=Cc1ccccc1",
    "O=C(Cl)c1ccccc1", "ClS(=O)(=O)c1ccccc1",
    # azines / azoles
    "c1ccncc1", "Clc1ccncc1", "Nc1ccncc1", "c1cnc2ccccc2c1",
    "Clc1ncccn1", "Clc1nccnc1Cl", "Clc1ncc(Cl)cn1", "Nc1ncccn1",
    "c1cc[nH]c1", "c1ccc2[nH]ccc2c1", "Cn1ccc2ccccc21", "c1cn[nH]c1",
    "c1ncc[nH]1", "c1nnc[nH]1", "c1ccsc1", "c1ccoc1",
    # aliphatic acids / amines / alcohols
    "CC(=O)Cl", "C=CC(=O)Cl", "C=CC(=O)O", "CCC(=O)O", "CC(C)C(=O)O",
    "OCCO", "OCCN", "NCCN", "NCCO", "CN(C)CCN", "CN(C)CCCl",
    "CNCCN(C)C", "CN1CCNCC1", "OC1CCNCC1", "NC1CCNCC1", "O=C1CCNCC1",
    "C1COCCN1", "C1CNCCN1", "OCC1CCNCC1",
    # protected / activated reagents
    "CC(C)(C)OC(=O)OC(=O)OC(C)(C)C", "ClCc1ccccc1", "CI", "CBr",
    "O=S(=O)(OC)OC", "O=C(OC(=O)C(F)(F)F)C(F)(F)F",
    # boron / organometallic partners
    "CC1(C)OB(OC1(C)C)c1ccccc1", "OB(O)C1CC1",
    # misc heteroaryl building blocks common in kinase-inhibitor work
    "COc1ccccc1N", "COc1cc(N)ccc1", "Nc1ccc(F)cc1", "Nc1ccc(Cl)cc1",
    "Nc1cccc([N+](=O)[O-])c1", "O=[N+]([O-])c1ccc(F)cc1",
    "O=[N+]([O-])c1cc(F)ccc1N", "Cc1ccc(N)cc1",
    "COc1cc([N+](=O)[O-])c(F)cc1N", "COc1cc(F)ccc1[N+](=O)[O-]",
    "CNCCN(C)C", "Clc1ccnc(Cl)n1", "Nc1nccc(Cl)n1",
    "Cn1ccc2ccccc21", "Clc1ccnc(Cl)n1",
    "CC(=O)c1ccccc1", "O=C(O)CC(=O)O", "CCOC(=O)CC(=O)OCC",
    "NC(=N)N", "NC(N)=S", "O=C(N)N",
    "C=CC(=O)N", "CC(C)(C)[Si](C)(C)Cl",
    "O=C(O)C(F)(F)F", "FC(F)(F)c1ccccc1", "N#CC#N",
    "OCc1ccccc1", "O=Cc1ccc(F)cc1", "CC(C)(C)OC(=O)N1CCNCC1",
    "Cc1ccc(S(=O)(=O)Cl)cc1", "O=S(=O)(Cl)CC",
    "NCC1CC1", "NC1CC1", "NC1CCCCC1", "CCCCN", "CC(C)N", "CCNCC",
    "OC(=O)c1ccncc1", "OC(=O)c1cccnc1", "OC(=O)c1ccc(Cl)cc1",
    "OC(=O)c1ccc([N+](=O)[O-])cc1", "OC(=O)c1ccc(N)cc1",
    "Brc1ccc(Br)cc1", "Brc1ccncc1", "Brc1cccnc1", "Ic1ccncc1",
    "C#Cc1ccccc1", "C#C[Si](C)(C)C", "C=Cc1ccccc1",
]


@lru_cache(maxsize=1)
def _common_set() -> frozenset[str]:
    out = set()
    for smi in _COMMON:
        mol = Chem.MolFromSmiles(smi)
        if mol is not None:
            out.add(Chem.MolToSmiles(mol))
    return frozenset(out)


@lru_cache(maxsize=1)
def _aizynth_stock() -> frozenset[str] | None:
    """Load the real AiZynthFinder stock file if one is configured."""
    path = os.environ.get("AIZYNTH_STOCK")
    if not path or not os.path.exists(path):
        return None
    try:
        if path.endswith((".hdf5", ".h5")):
            import pandas as pd

            df = pd.read_hdf(path, "table")
            col = "inchi_key" if "inchi_key" in df.columns else df.columns[0]
            return frozenset(df[col].astype(str))
        with open(path, encoding="utf-8") as fh:
            return frozenset(line.strip() for line in fh if line.strip())
    except Exception:  # noqa: BLE001
        return None


def stock_model_name() -> str:
    return "aizynthfinder-stock" if _aizynth_stock() is not None else "surrogate-heuristic"


# ----------------------------------------------------------------------
# Complexity heuristic
# ----------------------------------------------------------------------
_EXOTIC = Chem.MolFromSmarts("[!#1!#5!#6!#7!#8!#9!#14!#15!#16!#17!#35!#53]")


@lru_cache(maxsize=100_000)
def complexity_smiles(smiles: str) -> float:
    mol = Chem.MolFromSmiles(smiles)
    return 1.0 if mol is None else complexity(mol)


def complexity(mol: Chem.Mol) -> float:
    """A small 0-1 score; 0 = trivial building block, 1 = very complex."""
    mw = Descriptors.MolWt(mol)
    rings = rdMolDescriptors.CalcNumRings(mol)
    stereo = len(Chem.FindMolChiralCenters(mol, includeUnassigned=True, useLegacyImplementation=False))
    rotb = rdMolDescriptors.CalcNumRotatableBonds(mol)
    score = (
        min(mw / 500.0, 1.0) * 0.40
        + min(rings / 5.0, 1.0) * 0.25
        + min(stereo / 4.0, 1.0) * 0.20
        + min(rotb / 10.0, 1.0) * 0.15
    )
    return round(min(score, 1.0), 3)


@lru_cache(maxsize=100_000)
def is_buyable(smiles: str) -> bool:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return False
    canon = Chem.MolToSmiles(mol)

    real = _aizynth_stock()
    if real is not None:
        key = Chem.MolToInchiKey(mol)
        if key in real or canon in real:
            return True
        # real stock is authoritative, but still accept the tiny-molecule case
        return mol.GetNumHeavyAtoms() <= 3

    if canon in _common_set():
        return True
    if mol.HasSubstructMatch(_EXOTIC):
        return False
    heavy = mol.GetNumHeavyAtoms()
    if heavy <= 4:
        return True
    return (
        heavy <= 22
        and complexity(mol) <= 0.30
        and Descriptors.MolWt(mol) <= 320
        and rdMolDescriptors.CalcNumRings(mol) <= 2
        and len(Chem.FindMolChiralCenters(mol, includeUnassigned=True,
                                          useLegacyImplementation=False)) <= 1
    )


if __name__ == "__main__":  # pragma: no cover
    tests = [
        ("Nc1ccccc1", True),
        ("CC(=O)O", True),
        ("CC(=O)Nc1ccccc1", True),
        ("CC(C)c1nc(cs1)CN(C)C(=O)NC(C(C)C)C(=O)NC(Cc1ccccc1)CC(O)C(Cc1ccccc1)NC(=O)OCc1csc(n1)C(C)C", False),
    ]
    print("stock model:", stock_model_name())
    for smi, want in tests:
        got = is_buyable(smi)
        print(f"{'ok ' if got == want else 'BAD'} {got!s:5} {smi[:60]}")
