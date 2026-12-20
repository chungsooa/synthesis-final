"""Extract the training grid's component vocabulary from the HTE spreadsheet.

The Dreher & Doyle plates are a combinatorial grid. This script reads the
spreadsheet, canonicalises every distinct aryl halide, ligand, base and
additive that appears in it, and writes them to
`models/drfp_bh_domain.json`.

`domain.py` then refuses to quote a yield for any reaction whose reactant side
contains a component outside that list, which is a much tighter -- and much more
honest -- test than "is this a C-N coupling?".

    python3 -I -W ignore build_domain.py <xlsx path> <output dir> [sheet ...]
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rdkit import Chem, RDLogger  # noqa: E402

import train_drfp_model as T  # noqa: E402

RDLogger.DisableLog("rdApp.*")


def canon(smiles: str) -> str | None:
    mol = Chem.MolFromSmiles(smiles)
    return None if mol is None else Chem.MolToSmiles(mol)


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    xlsx, outdir = sys.argv[1], sys.argv[2]
    sheets = sys.argv[3:] or ["FullCV_01"]
    os.makedirs(outdir, exist_ok=True)

    halides: set[str] = set()
    ligands: set[str] = set()
    bases: set[str] = set()
    additives: set[str] = set()

    for sheet in sheets:
        for rec in T.read_sheet(xlsx, sheet):
            for raw, bucket in (
                (rec.get("Aryl halide", ""), halides),
                (rec.get("Ligand", ""), ligands),
                (rec.get("Base", ""), bases),
                (rec.get("Additive", ""), additives),
            ):
                c = canon(raw)
                if c:
                    bucket.add(c)

    amine = canon(T.METHYLANILINE)
    catalyst = canon(T.PD_CATALYST_RAW)

    domain = {
        "source": "Dreher & Doyle Buchwald-Hartwig HTE plates",
        "sheets": sheets,
        "note": (
            "The training set is a combinatorial grid. A reaction is only inside the "
            "applicability domain when every component on its reactant side appears in "
            "these lists. Matching the reaction class alone is not sufficient."
        ),
        "aryl_halides": sorted(halides),
        "amines": [amine] if amine else [],
        "catalysts": [catalyst] if catalyst else [],
        "ligands": sorted(ligands),
        "bases": sorted(bases),
        "additives": sorted(additives),
        "counts": {
            "aryl_halides": len(halides),
            "amines": 1 if amine else 0,
            "catalysts": 1 if catalyst else 0,
            "ligands": len(ligands),
            "bases": len(bases),
            "additives": len(additives),
        },
    }

    path = os.path.join(outdir, "drfp_bh_domain.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(domain, fh, indent=2, ensure_ascii=False)
    print(json.dumps(domain["counts"], indent=2))
    print("wrote", path)


if __name__ == "__main__":
    main()
