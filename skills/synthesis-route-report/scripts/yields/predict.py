"""Yield prediction for a planned route.

Three estimators, in order of preference, and the report always says which one
produced each number:

1. `rxn_yields` BERT regressor, when a fine-tuned checkpoint is available
   (`yields/rxn_yields_adapter.py`, https://github.com/rxn4chemistry/rxn_yields).
2. The DRFP + XGBoost model trained here on the Buchwald-Hartwig HTE plates
   (`train_drfp_model.py`, https://github.com/reymond-group/drfp).  It is only
   quoted when the query reaction is inside its applicability domain, which is
   measured as the DRFP Tanimoto similarity to the nearest training reaction.
3. A reaction-class prior with substrate penalties -- a transparent fallback,
   clearly labelled as such, used when the route's chemistry is outside the
   HTE domain (which is the normal case for a multi-step drug synthesis).

Point 2 deserves emphasis: a C-N coupling model trained on one aryl halide
series and one aniline cannot be expected to transfer to an amide coupling or a
pyrazole condensation.  Quoting it there would be the single easiest way to
produce confident nonsense, so the applicability-domain gate is enforced rather
than advisory.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

import numpy as np

try:
    from . import domain  # type: ignore
except ImportError:
    import domain  # type: ignore

try:
    from drfp import DrfpEncoder
except ImportError:  # pragma: no cover
    DrfpEncoder = None  # type: ignore

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_MODEL_DIR = os.environ.get(
    "DRFP_MODEL_DIR",
    os.path.normpath(os.path.join(_HERE, "..", "..", "..", "..", "models")),
)

# Tanimoto to the nearest training reaction below which the DRFP model is not
# quoted.  0.40 is deliberately generous for a 2048-bit fingerprint; anything
# below it shares almost no differential substructure with the training set.
AD_THRESHOLD = 0.40

# ----------------------------------------------------------------------
# Reaction-class priors
# ----------------------------------------------------------------------
# Typical isolated yields for the transformation class on a drug-like
# substrate, as reported in process and medicinal-chemistry literature.
# (low, typical, high) in percent.
_PRIORS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "..", "..", "references", "class_priors.json")


def _load_class_priors() -> dict[str, tuple[int, int, int]]:
    """Reaction-class priors, read from the reference file.

    They live in `references/class_priors.json` rather than in this module so
    that every number the report prints can be traced to a file a reader can
    open, and so `check_numbers.py` can verify them.
    """
    with open(os.path.normpath(_PRIORS_PATH), encoding="utf-8") as fh:
        data = json.load(fh)
    return {k: (v["low"], v["typical"], v["high"])
            for k, v in data["class_priors"].items()}


CLASS_PRIORS: dict[str, tuple[int, int, int]] = _load_class_priors()

# Substructure penalties applied on top of the class prior, in percentage points.
PENALTIES = [
    ("C=CC(=O)N", 6, "Michael acceptor in the substrate: oligomerisation and amine addition"),
    ("[NX3;H2][cX3]", 5, "second free aniline NH2: competing acylation / N-arylation"),
    ("[OX2H][cX3]", 4, "free phenol: deprotonated under the basic coupling conditions"),
    ("[SX2H]", 10, "free thiol: poisons the palladium catalyst"),
    ("[nX2][cX3]B(O)O", 12, "alpha-heteroaryl boronic acid: protodeboronation"),
]


@lru_cache(maxsize=1)
def _load_drfp_model() -> dict[str, Any] | None:
    path = os.path.join(_DEFAULT_MODEL_DIR, "drfp_bh_xgb.ubj")
    card = os.path.join(_DEFAULT_MODEL_DIR, "drfp_bh_model_card.json")
    fps = os.path.join(_DEFAULT_MODEL_DIR, "drfp_bh_train_fps.npz")
    if not (os.path.exists(path) and os.path.exists(fps) and DrfpEncoder is not None):
        return None
    try:
        from xgboost import XGBRegressor

        model = XGBRegressor()
        model.load_model(path)
        with open(card, encoding="utf-8") as fh:
            bundle = json.load(fh)
        bundle["model"] = model
        data = np.load(fps)
        bundle["train_X"] = data["X"].astype(np.uint8)
        metrics_path = os.path.join(_DEFAULT_MODEL_DIR, "drfp_bh_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path, encoding="utf-8") as fh:
                bundle["metrics"] = json.load(fh)
        return bundle
    except Exception:  # noqa: BLE001
        return None


def _tanimoto_max(query: np.ndarray, train: np.ndarray) -> float:
    """Highest Tanimoto between one binary fingerprint and a training matrix."""
    q = query.astype(np.float32)
    t = train.astype(np.float32)
    inter = t @ q
    union = t.sum(axis=1) + q.sum() - inter
    with np.errstate(divide="ignore", invalid="ignore"):
        sim = np.where(union > 0, inter / union, 0.0)
    return float(sim.max()) if sim.size else 0.0


def predict_drfp(reaction_smiles: str) -> dict[str, Any] | None:
    """DRFP + XGBoost prediction, gated on the applicability domain."""
    bundle = _load_drfp_model()
    if bundle is None:
        return None
    try:
        fp = DrfpEncoder.encode(
            [reaction_smiles],
            n_folded_length=bundle["n_bits"],
            radius=bundle["radius"],
            show_progress_bar=False,
        )[0]
    except Exception:  # noqa: BLE001
        return None
    arr = np.asarray(fp, dtype=np.uint8)
    similarity = _tanimoto_max(arr, bundle["train_X"])
    value = float(np.clip(bundle["model"].predict(arr.reshape(1, -1))[0], 0.0, 100.0))

    # The gate is on the components of the reaction, not on its reaction class.
    # See yields/domain.py for why class-level matching is not enough.
    verdict = domain.verdict(reaction_smiles, similarity)
    in_domain = verdict["in_domain"]
    metrics = bundle.get("metrics", {})
    return {
        "source": "drfp-xgboost (Buchwald-Hartwig HTE grid)",
        "value_percent": round(value, 1) if in_domain else None,
        "not_predicted": not in_domain,
        "applicability": verdict,
        "nearest_training_tanimoto": round(similarity, 3),
        "in_applicability_domain": in_domain,
        "training_data": metrics.get("dataset"),
        "training_split": metrics.get("sheet"),
        "model_test_r2": metrics.get("r2"),
        "model_test_rmse": metrics.get("rmse"),
        "comment": verdict["explanation"],
    }


def predict_prior(rxn_class: str, reactants: list[str], product: str) -> dict[str, Any]:
    """Reaction-class prior with substrate penalties."""
    from rdkit import Chem, RDLogger

    RDLogger.DisableLog("rdApp.*")

    low, typical, high = CLASS_PRIORS.get(rxn_class, (30, 55, 80))
    applied: list[str] = []
    total_penalty = 0
    mols = [Chem.MolFromSmiles(s) for s in [*reactants, product]]
    for smarts, pts, why in PENALTIES:
        patt = Chem.MolFromSmarts(smarts)
        if patt is None:
            continue
        if any(m is not None and m.HasSubstructMatch(patt) for m in mols):
            total_penalty += pts
            applied.append(f"-{pts} pp: {why}")
    est = max(5, typical - total_penalty)
    return {
        "source": "reaction-class prior",
        "value_percent": est,
        "range_percent": [max(5, low - total_penalty), min(99, high - total_penalty)],
        "class_typical_percent": typical,
        "penalties": applied,
        "comment": (
            "Literature-typical isolated yield for this transformation class, adjusted for the "
            "functional groups present. It is a prior, not a prediction from the substrate's "
            "structure, and should be read as an order-of-magnitude expectation."
        ),
    }


def _similarity_to_training(reaction_smiles: str) -> float | None:
    """Maximum DRFP Tanimoto to the training reactions, or None if unavailable."""
    bundle = _load_drfp_model()
    if bundle is None:
        return None
    try:
        fp = DrfpEncoder.encode(
            [reaction_smiles],
            n_folded_length=bundle["n_bits"],
            radius=bundle["radius"],
            show_progress_bar=False,
        )[0]
    except Exception:  # noqa: BLE001
        return None
    return round(_tanimoto_max(np.asarray(fp, dtype=np.uint8), bundle["train_X"]), 3)


def _gate(estimate: dict[str, Any], reaction_smiles: str) -> dict[str, Any]:
    """Apply the Buchwald-Hartwig applicability verdict to an estimate.

    Both shipped yield models are trained on the same grid, so they share one
    gate.  An estimate that fails it keeps its raw number under
    ``raw_value_percent`` -- hiding it would make the report impossible to
    audit -- but ``value_percent`` becomes None so nothing downstream can quote
    it as a prediction.
    """
    similarity = _similarity_to_training(reaction_smiles)
    verdict = domain.verdict(reaction_smiles, similarity)
    if verdict["in_domain"]:
        estimate["applicability"] = verdict
        estimate["in_applicability_domain"] = True
        estimate["nearest_training_tanimoto"] = similarity
        return estimate

    raw = estimate.get("value_percent")
    estimate["raw_value_percent"] = round(raw, 1) if raw is not None else None
    estimate["value_percent"] = None
    estimate["not_predicted"] = True
    estimate["applicability"] = verdict
    estimate["in_applicability_domain"] = False
    estimate["nearest_training_tanimoto"] = similarity
    estimate["comment"] = verdict["explanation"]
    return estimate


def predict_step(step: dict[str, Any]) -> dict[str, Any]:
    """Best available estimate for one route step, with full provenance."""
    rxn_smiles = step["reaction_smiles"]
    estimates: list[dict[str, Any]] = []

    try:  # 1. the real rxn_yields BERT model, if a checkpoint is configured
        from .rxn_yields_adapter import predict as bert_predict  # type: ignore
    except ImportError:
        try:
            from rxn_yields_adapter import predict as bert_predict  # type: ignore
        except ImportError:
            bert_predict = None  # type: ignore
    if bert_predict is not None:
        got = bert_predict(rxn_smiles)
        if got is not None:
            # Yield-BERT was fine-tuned on the same Buchwald-Hartwig HTE grid as
            # the DRFP model, so the same applicability gate has to hold for it.
            # Without this it happily returns a number for an amide coupling,
            # which is the exact failure the brief warns about: a reaction-class
            # match is not enough, and here the class does not even match.
            estimates.append(_gate(got, rxn_smiles))

    drfp = predict_drfp(rxn_smiles)
    if drfp is not None:
        estimates.append(drfp)

    prior = predict_prior(step["rxn_class"], step["reactants"], step["product"])
    estimates.append(prior)

    chosen = next(
        (e for e in estimates if e.get("value_percent") is not None
         and e["source"] != "reaction-class prior"),
        prior,
    )
    return {
        "headline_percent": chosen["value_percent"],
        "headline_source": chosen["source"],
        "estimates": estimates,
    }


def route_yield(steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Per-step estimates plus the compounded overall yield."""
    per_step = [predict_step(s) for s in steps]

    # An overall yield is only computed when every step has a *model* value.
    # Multiplying reaction-class priors produces a number that looks like a
    # prediction and ranks routes by it, which is exactly what the brief
    # forbids: a value no model produced must not be manufactured.
    modelled = [e for e in per_step
                if e["headline_percent"] is not None
                and e["headline_source"] != "reaction-class prior"]
    if len(modelled) == len(per_step) and per_step:
        product = 1.0
        for est in per_step:
            product *= est["headline_percent"] / 100.0
        overall: float | None = round(product * 100.0, 1)
        reason = None
    else:
        overall = None
        n = len(per_step) - len(modelled)
        reason = (f"{len(per_step)}단계 중 {n}단계가 적용범위 밖이라 모델 수율이 없다. "
                  "반응군 전형값을 곱해 전체 수율을 만들지 않는다.")
    return {
        "per_step": per_step,
        "overall_percent": overall,
        "overall_not_computed_reason": reason,
        "comment": (
            "전체 값은 단계별 모델 수율을 그대로 곱한 것이다. 모든 단계를 따로 돌리고 "
            "따로 정제한다고 보았으므로, 중간체를 분리하지 않고 이어 돌리거나 회수를 "
            "넣은 공정이라면 이보다 높아진다."
            if overall is not None else reason
        ),
    }


if __name__ == "__main__":  # pragma: no cover
    import sys

    rxn = sys.argv[1] if len(sys.argv) > 1 else (
        "Clc1ccccn1.Cc1ccc(N)cc1>>Cc1ccc(Nc2ccccn2)cc1"
    )
    print(json.dumps(predict_drfp(rxn), indent=2))
    print(json.dumps(predict_prior("snar", [rxn.split(">>")[0]], rxn.split(">>")[1]), indent=2))
