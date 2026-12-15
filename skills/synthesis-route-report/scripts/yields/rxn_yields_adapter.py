"""Run the rxn_yields fine-tuned BERT regressor without simpletransformers.

https://github.com/rxn4chemistry/rxn_yields ships its fine-tuned checkpoints in
the repository (`trained_models/buchwald_hartwig/...`).  Those checkpoints were
produced with simpletransformers 0.34.4 on transformers 2.11 / torch 1.5 and
Python 3.6, a stack that no longer installs on a current machine.

The checkpoint itself, though, is a plain `BertForSequenceClassification` with
`num_labels = 1`, so it loads directly in a modern `transformers`.  Two details
have to be reproduced by hand:

1. **Tokenisation.**  rxnfp tokenises reaction SMILES with a regex that keeps
   bracket atoms, two-letter elements and ring-closure digits as single tokens,
   then looks them up in the checkpoint's own `vocab.txt`.  A stock
   `BertTokenizer` would split `[Pd+2]` into pieces that are not in the vocab.
2. **Label scaling.**  Training normalised the yields to zero mean and unit
   variance over the training split, so the raw model output has to be
   multiplied by the training standard deviation and shifted by the training
   mean.  Those two numbers come from the same split the checkpoint is named
   after (`FullCV_01_split_2768` = first 2768 rows of sheet FullCV_01).

Configure with:

    export RXN_YIELDS_CHECKPOINT=<repo>/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10
    export RXN_YIELDS_LABEL_MEAN=<training mean>
    export RXN_YIELDS_LABEL_STD=<training std>

`calibrate.py` in this directory computes the mean and std from the source
spreadsheet and writes them next to the checkpoint, so they do not have to be
typed by hand.
"""

from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from typing import Any

# The rxnfp reaction-SMILES tokenisation pattern.
SMILES_TOKEN_RE = re.compile(
    r"(\[[^\]]+]|Br?|Cl?|N|O|S|P|F|I|b|c|n|o|s|p|\(|\)|\.|=|#|-|\+|\\|\/|:|~|@|\?|>>?|\*|\$|\%[0-9]{2}|[0-9])"
)
# `>>` must come before `>` in the alternation: the checkpoint's vocabulary
# carries the reaction arrow as one token, and splitting it into two `>` makes
# every reaction carry two [UNK] at exactly the point the model needs to know
# where the reactants end. That alone cost 0.09 of R2.

MAX_SEQ_LENGTH = 300


def _checkpoint_dir() -> str | None:
    path = os.environ.get("RXN_YIELDS_CHECKPOINT")
    if path and os.path.isdir(path):
        return path
    return None


@lru_cache(maxsize=1)
def _label_scaling() -> tuple[float, float]:
    """(mean, std) used to normalise the training labels."""
    env_mean = os.environ.get("RXN_YIELDS_LABEL_MEAN")
    env_std = os.environ.get("RXN_YIELDS_LABEL_STD")
    if env_mean and env_std:
        return float(env_mean), float(env_std)
    ckpt = _checkpoint_dir()
    if ckpt:
        side = os.path.join(ckpt, "label_scaling.json")
        if os.path.exists(side):
            with open(side, encoding="utf-8") as fh:
                d = json.load(fh)
            return float(d["mean"]), float(d["std"])
    # Buchwald-Hartwig FullCV_01, first 2768 rows. Recomputed by calibrate.py.
    return 27.66, 26.34


@lru_cache(maxsize=1)
def _load() -> tuple[Any, dict[str, int]] | None:
    ckpt = _checkpoint_dir()
    if ckpt is None:
        return None
    try:
        import torch
        from transformers import BertForSequenceClassification
    except ImportError:
        return None
    try:
        model = BertForSequenceClassification.from_pretrained(ckpt)
        model.eval()
        vocab: dict[str, int] = {}
        with open(os.path.join(ckpt, "vocab.txt"), encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                vocab[line.rstrip("\n")] = i
        torch.set_grad_enabled(False)
        return model, vocab
    except Exception:  # noqa: BLE001
        return None


def tokenize(reaction_smiles: str, vocab: dict[str, int]) -> list[int]:
    tokens = SMILES_TOKEN_RE.findall(reaction_smiles)
    unk = vocab.get("[UNK]", 1)
    ids = [vocab.get("[CLS]", 2)]
    ids += [vocab.get(t, unk) for t in tokens][: MAX_SEQ_LENGTH - 2]
    ids.append(vocab.get("[SEP]", 3))
    return ids


def predict_many(reaction_smiles: list[str], batch_size: int = 16) -> list[float] | None:
    loaded = _load()
    if loaded is None:
        return None
    import torch

    model, vocab = loaded
    mean, std = _label_scaling()
    out: list[float] = []
    for start in range(0, len(reaction_smiles), batch_size):
        chunk = reaction_smiles[start:start + batch_size]
        encoded = [tokenize(s, vocab) for s in chunk]
        width = max(len(e) for e in encoded)
        pad = vocab.get("[PAD]", 0)
        input_ids = torch.tensor([e + [pad] * (width - len(e)) for e in encoded])
        attention = torch.tensor([[1] * len(e) + [0] * (width - len(e)) for e in encoded])
        logits = model(input_ids=input_ids, attention_mask=attention).logits
        for v in logits.squeeze(-1).tolist():
            out.append(float(v) * std + mean)
    return out


def predict(reaction_smiles: str) -> dict[str, Any] | None:
    """Single-reaction prediction in the shape `yields/predict.py` expects."""
    got = predict_many([reaction_smiles])
    if got is None:
        return None
    value = max(0.0, min(100.0, got[0]))
    return {
        "source": "rxn_yields (BERT regression, Buchwald-Hartwig fine-tune)",
        "value_percent": round(value, 1),
        "checkpoint": os.path.basename(os.path.dirname(_checkpoint_dir() or "")),
        "comment": (
            "Fine-tuned on the Dreher & Doyle C-N coupling plates. Like the DRFP model it is "
            "only meaningful for reactions of that type; a value quoted for another reaction "
            "class is extrapolation."
        ),
    }


if __name__ == "__main__":  # pragma: no cover
    import sys

    if _checkpoint_dir() is None:
        print("RXN_YIELDS_CHECKPOINT is not set to a checkpoint directory")
        raise SystemExit(1)
    rxns = sys.argv[1:] or [
        "Brc1ccccn1.Cc1ccc(N)cc1.CC(C)c1cc(C(C)C)c(-c2ccccc2P(C2CCCCC2)C2CCCCC2)c(C(C)C)c1"
        ".CN(C)P(=NP(N(C)C)(N(C)C)=NC(C)(C)C)(N(C)C)N(C)C.CC1=CC(C)=NO1"
        ">>Cc1ccc(Nc2ccccn2)cc1"
    ]
    for r in rxns:
        print(json.dumps(predict(r), indent=2))
