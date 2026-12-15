"""Applicability-domain test for the yield models.

Why this file exists
--------------------
Both trained yield models in this project -- the DRFP + XGBoost model and the
rxn_yields BERT checkpoint -- were fitted on the Dreher & Doyle
Buchwald-Hartwig plates. That is a *combinatorial* data set: 15 aryl halides x
4 ligands x 3 bases x 23 additives, with one single amine (p-toluidine) and one
single palladium precatalyst throughout.

A model fitted on that is not a yield model for C-N couplings. It is a yield
model for *that grid*. Deciding applicability by reaction class -- "this step is
a Buchwald-Hartwig, so the model applies" -- is wrong, and it is wrong in the
dangerous direction: the model will answer confidently for a substrate it has
never seen anything like.

So the gate here is on the components, not the class:

1. every component on the reactant side must be one the training set contains
   (aryl halide, amine, catalyst, ligand, base, additive); and
2. the DRFP Tanimoto to the nearest training reaction must clear a threshold.

Both have to pass. If either fails the verdict is "예측하지 못함" (not
predicted) and the caller must not quote a number. There is no partial credit
and no automatic fallback to a different model that happens to answer.

The component vocabulary is extracted from the source spreadsheet by
`build_domain.py` and stored in `models/drfp_bh_domain.json`, so the rule is
data-derived rather than hand-written.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")

TANIMOTO_THRESHOLD = 0.40


def _model_dir() -> str:
    return os.environ.get(
        "DRFP_MODEL_DIR",
        os.path.normpath(
            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "..", "..", "..", "models")
        ),
    )


@lru_cache(maxsize=1)
def vocabulary() -> dict[str, Any] | None:
    path = os.path.join(_model_dir(), "drfp_bh_domain.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def canon(smiles: str) -> str | None:
    mol = Chem.MolFromSmiles(smiles)
    return None if mol is None else Chem.MolToSmiles(mol)


def check_components(reaction_smiles: str) -> dict[str, Any]:
    """Is every reactant-side component present in the training grid?"""
    vocab = vocabulary()
    if vocab is None:
        return {
            "checked": False,
            "in_domain": False,
            "reason": "성분 어휘사전이 없다. yields/build_domain.py를 먼저 실행할 것.",
            "unknown_components": [],
        }

    known: set[str] = set()
    for key in ("aryl_halides", "amines", "catalysts", "ligands", "bases", "additives"):
        known.update(vocab.get(key, []))

    left = reaction_smiles.split(">>")[0]
    components = [c for c in left.split(".") if c]
    unknown: list[str] = []
    for comp in components:
        c = canon(comp)
        # RDKit writes the Pd precatalyst with a `~` dative bond but cannot read
        # that string back, so canonicalisation round-trips to None for it.
        # Compare the raw string too rather than calling the catalyst unknown.
        if c is not None and c in known:
            continue
        if comp in known:
            continue
        unknown.append(comp)

    return {
        "checked": True,
        "in_domain": not unknown,
        "n_components": len(components),
        "unknown_components": unknown,
        "reason": (
            "반응물 성분이 모두 학습 그리드 어휘에 있다"
            if not unknown
            else f"반응물 성분 {len(components)}개 중 {len(unknown)}개가 학습 그리드 어휘에 없다"
        ),
    }


def verdict(reaction_smiles: str, tanimoto: float | None) -> dict[str, Any]:
    """Combine the component check and the fingerprint-similarity check."""
    comp = check_components(reaction_smiles)
    sim_ok = tanimoto is not None and tanimoto >= TANIMOTO_THRESHOLD
    in_domain = bool(comp["in_domain"]) and sim_ok

    if in_domain:
        explanation = (
            f"적용범위 내. 반응물 성분 {comp['n_components']}개가 모두 학습 그리드에 있고, "
            f"학습 반응과의 최대 Tanimoto 유사도가 {tanimoto:.2f}로 기준 {TANIMOTO_THRESHOLD}를 넘는다."
        )
    elif not comp["in_domain"]:
        shown = ", ".join(f"`{c}`" for c in comp["unknown_components"][:4])
        explanation = (
            "적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: "
            f"{shown}. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 "
            "이 모델의 출력은 외삽이다."
        )
    else:
        explanation = (
            "적용범위 밖 — 예측하지 못함. 성분은 학습 그리드에 있으나 "
            f"학습 반응과의 최대 Tanimoto 유사도가 {tanimoto if tanimoto is not None else 0:.2f}로 "
            f"기준 {TANIMOTO_THRESHOLD}에 못 미친다."
        )

    return {
        "in_domain": in_domain,
        "component_check": comp,
        "nearest_training_tanimoto": None if tanimoto is None else round(tanimoto, 3),
        "tanimoto_threshold": TANIMOTO_THRESHOLD,
        "explanation": explanation,
    }


if __name__ == "__main__":  # pragma: no cover
    import sys

    rxn = sys.argv[1] if len(sys.argv) > 1 else (
        "CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>"
        "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N"
    )
    print(json.dumps(verdict(rxn, 0.05), indent=2, ensure_ascii=False))
