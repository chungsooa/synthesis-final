"""Train a DRFP + gradient-boosting yield model on the Buchwald-Hartwig HTE set.

This reproduces the yield-prediction protocol of the DRFP paper (Probst,
Schwaller & Reymond, *Digital Discovery* 2022) with the dataset used by
rxn_yields (Schwaller et al., *Mach. Learn.: Sci. Technol.* 2021):

* data  : Dreher & Doyle C-N cross-coupling HTE plates (3 955 reactions),
          `data/Buchwald-Hartwig/Dreher_and_Doyle_input_data.xlsx` in
          https://github.com/rxn4chemistry/rxn_yields
* split : the paper's own `FullCV_01` ordering, first 70 % train / last 30 % test
* features : `DrfpEncoder.encode`, 2048 bits, radius 3
          (https://github.com/reymond-group/drfp)
* model : XGBoost regressor

The reaction SMILES are assembled with `generate_buchwald_hartwig_rxns` from
rxn_yields, reimplemented here so the script has no dependency on that repo's
(Python 3.6-era) environment.

Usage
-----
    python3 -I train_drfp_model.py <xlsx path> <output dir> [sheet]

The .xlsx is third-party data: it is read with openpyxl only, and the script is
run with `-I` so nothing is imported from the data directory.
"""

from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import openpyxl
from drfp import DrfpEncoder
from rdkit import Chem, RDLogger
from rdkit.Chem import rdChemReactions
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

RDLogger.DisableLog("rdApp.*")

# the forward template and the fixed partners, exactly as in rxn_yields/data.py
FWD_TEMPLATE = (
    "[F,Cl,Br,I]-[c;H0;D3;+0:1](:[c,n:2]):[c,n:3]."
    "[NH2;D1;+0:4]-[c:5]>>[c,n:2]:[c;H0;D3;+0:1](:[c,n:3])-[NH;D2;+0:4]-[c:5]"
)
METHYLANILINE = "Cc1ccc(N)cc1"
PD_CATALYST_RAW = "O=S(=O)(O[Pd]1~[NH2]C2C=CC=CC=2C2C=CC=CC1=2)C(F)(F)F"

N_BITS = 2048
RADIUS = 3
TRAIN_FRACTION = 0.70


def read_sheet(path: str, sheet: str) -> list[dict[str, str]]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if sheet not in wb.sheetnames:
        raise SystemExit(f"sheet {sheet!r} not in {wb.sheetnames}")
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    header = [str(c).strip() for c in rows[0]]
    out = []
    for row in rows[1:]:
        if row is None or row[0] is None:
            continue
        rec = {h: ("" if v is None else str(v).strip()) for h, v in zip(header, row)}
        out.append(rec)
    return out


def build_reactions(records: list[dict[str, str]]) -> tuple[list[str], list[float]]:
    rxn = rdChemReactions.ReactionFromSmarts(FWD_TEMPLATE)
    aniline = Chem.MolFromSmiles(METHYLANILINE)
    pd_catalyst = Chem.MolToSmiles(Chem.MolFromSmiles(PD_CATALYST_RAW))

    cache: dict[str, str] = {}

    def canon(smi: str) -> str:
        if smi not in cache:
            mol = Chem.MolFromSmiles(smi)
            cache[smi] = "" if mol is None else Chem.MolToSmiles(mol)
        return cache[smi]

    rxns: list[str] = []
    ys: list[float] = []
    skipped = 0
    for rec in records:
        halide_raw = rec.get("Aryl halide", "")
        halide_mol = Chem.MolFromSmiles(halide_raw)
        if halide_mol is None:
            skipped += 1
            continue
        products = rxn.RunReactants((halide_mol, aniline))
        smis = {Chem.MolToSmiles(p[0]) for p in products}
        if len(smis) != 1:
            skipped += 1
            continue
        product = smis.pop()
        parts = [
            canon(halide_raw),
            METHYLANILINE,
            pd_catalyst,
            canon(rec.get("Ligand", "")),
            canon(rec.get("Base", "")),
            canon(rec.get("Additive", "")),
        ]
        if any(p == "" for p in parts):
            skipped += 1
            continue
        try:
            y = float(rec.get("Output", ""))
        except ValueError:
            skipped += 1
            continue
        rxns.append(".".join(parts) + ">>" + product)
        ys.append(y)
    if skipped:
        print(f"  skipped {skipped} rows that could not be parsed")
    return rxns, ys


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    xlsx, outdir = sys.argv[1], sys.argv[2]
    sheet = sys.argv[3] if len(sys.argv) > 3 else "FullCV_01"
    os.makedirs(outdir, exist_ok=True)

    t0 = time.time()
    print(f"reading {xlsx} [{sheet}]")
    records = read_sheet(xlsx, sheet)
    print(f"  {len(records)} rows")

    print("building reaction SMILES with the rxn_yields forward template")
    rxns, ys = build_reactions(records)
    print(f"  {len(rxns)} reactions, yield range {min(ys):.1f}-{max(ys):.1f} %")

    print(f"encoding with DRFP (n_folded_length={N_BITS}, radius={RADIUS})")
    fps = DrfpEncoder.encode(rxns, n_folded_length=N_BITS, radius=RADIUS, show_progress_bar=False)
    X = np.asarray(fps, dtype=np.uint8)
    y = np.asarray(ys, dtype=np.float32)
    print(f"  X={X.shape}, mean bits set = {X.sum(axis=1).mean():.1f}")

    n_train = int(len(X) * TRAIN_FRACTION)
    X_tr, X_te = X[:n_train], X[n_train:]
    y_tr, y_te = y[:n_train], y[n_train:]
    print(f"split: {len(X_tr)} train / {len(X_te)} test (paper's {sheet} ordering)")

    model = XGBRegressor(
        n_estimators=999,
        max_depth=12,
        learning_rate=0.0129,
        min_child_weight=6,
        colsample_bytree=0.70,
        subsample=1.0,
        n_jobs=-1,
        random_state=42,
        tree_method="hist",
    )
    print("training XGBoost")
    model.fit(X_tr, y_tr)

    pred = np.clip(model.predict(X_te), 0.0, 100.0)
    metrics = {
        "dataset": "Buchwald-Hartwig HTE (Dreher & Doyle)",
        "sheet": sheet,
        "n_total": int(len(X)),
        "n_train": int(len(X_tr)),
        "n_test": int(len(X_te)),
        "fingerprint": f"DRFP {N_BITS} bits, radius {RADIUS}",
        "model": "XGBRegressor(n_estimators=999, max_depth=12, lr=0.0129)",
        "r2": round(float(r2_score(y_te, pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_te, pred))), 3),
        "mae": round(float(mean_absolute_error(y_te, pred)), 3),
        "train_seconds": round(time.time() - t0, 1),
        "reference_r2_drfp_paper": 0.954,
        "reference_source": "Probst, Schwaller & Reymond, Digital Discovery 2022, 1, 91 (Table 1, FullCV average)",
    }
    print(json.dumps(metrics, indent=2))

    # XGBoost's own UBJSON format rather than pickle: it is smaller,
    # it loads across library versions, and it does not execute anything on load.
    model.save_model(os.path.join(outdir, "drfp_bh_xgb.ubj"))
    with open(os.path.join(outdir, "drfp_bh_model_card.json"), "w", encoding="utf-8") as fh:
        json.dump({"n_bits": N_BITS, "radius": RADIUS, "target": "isolated yield (%)"}, fh, indent=2)
    # keep the training fingerprints for the applicability-domain check
    np.savez_compressed(os.path.join(outdir, "drfp_bh_train_fps.npz"), X=X_tr, y=y_tr)
    # keep the held-out predictions so the report can draw a parity plot: the
    # applicability gate refuses to score the imatinib steps, so this is the
    # only place the reader can see what the model does where it does apply.
    np.savez_compressed(os.path.join(outdir, "drfp_bh_test_predictions.npz"),
                        y_true=y_te, y_pred=pred)
    with open(os.path.join(outdir, "drfp_bh_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)
    print(f"wrote model + metrics to {outdir}")


if __name__ == "__main__":
    main()
