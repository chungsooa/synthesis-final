"""Check that the rxn_yields checkpoint reproduces its published R2.

The checkpoint `FullCV_01_split_2768` was trained on the first 2 768 rows of
sheet FullCV_01 of the Dreher & Doyle spreadsheet, and its own
`eval_results.txt` records r2 = 0.9485 on the remaining 1 187 rows.

This script rebuilds the same split, runs the checkpoint through
`rxn_yields_adapter.py` (modern transformers, no simpletransformers) and prints
the R2 it gets.  If the number comes out near 0.9485 the adapter's tokenisation
and label scaling are right; if it does not, they are wrong and the predictions
must not be used.

    python3 -I -W ignore validate_rxn_yields.py <xlsx path> <checkpoint dir> [sheet]
"""

from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import train_drfp_model as T  # noqa: E402

TRAIN_ROWS = 2768


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    xlsx, ckpt = sys.argv[1], sys.argv[2]
    sheet = sys.argv[3] if len(sys.argv) > 3 else "FullCV_01"

    os.environ["RXN_YIELDS_CHECKPOINT"] = ckpt

    records = T.read_sheet(xlsx, sheet)
    rxns, ys = T.build_reactions(records)
    y = np.asarray(ys, dtype=np.float64)

    mean = float(y[:TRAIN_ROWS].mean())
    std = float(y[:TRAIN_ROWS].std())
    print(f"training label scaling from {sheet}[:{TRAIN_ROWS}]: mean={mean:.4f} std={std:.4f}")
    os.environ["RXN_YIELDS_LABEL_MEAN"] = str(mean)
    os.environ["RXN_YIELDS_LABEL_STD"] = str(std)
    with open(os.path.join(ckpt, "label_scaling.json"), "w", encoding="utf-8") as fh:
        json.dump({"mean": mean, "std": std, "sheet": sheet, "train_rows": TRAIN_ROWS}, fh, indent=2)

    import rxn_yields_adapter as A  # imported after the env vars are set

    A._label_scaling.cache_clear()
    A._load.cache_clear()

    test_rxns = rxns[TRAIN_ROWS:]
    test_y = y[TRAIN_ROWS:]
    print(f"running {len(test_rxns)} held-out reactions through the checkpoint")
    t0 = time.time()
    preds = A.predict_many(test_rxns)
    if preds is None:
        raise SystemExit("checkpoint or torch/transformers not available")
    p = np.clip(np.asarray(preds, dtype=np.float64), 0.0, 100.0)

    ss_res = float(((test_y - p) ** 2).sum())
    ss_tot = float(((test_y - test_y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot
    rmse = float(np.sqrt(((test_y - p) ** 2).mean()))
    mae = float(np.abs(test_y - p).mean())

    result = {
        "checkpoint": ckpt,
        "sheet": sheet,
        "n_test": int(len(test_y)),
        "r2": round(r2, 4),
        "rmse": round(rmse, 3),
        "mae": round(mae, 3),
        "published_r2_in_eval_results_txt": 0.9485,
        "seconds": round(time.time() - t0, 1),
        "label_mean": round(mean, 4),
        "label_std": round(std, 4),
    }
    print(json.dumps(result, indent=2))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..",
                       "models", "rxn_yields_validation.json")
    out = os.path.normpath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    # keep the predictions so the report can put this model's parity plot next
    # to DRFP's on the identical split
    np.savez_compressed(os.path.join(os.path.dirname(out),
                                     "rxn_yields_test_predictions.npz"),
                        y_true=test_y, y_pred=p)
    print("wrote", out)


if __name__ == "__main__":
    main()
