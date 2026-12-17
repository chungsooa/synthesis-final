#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Atom-map each step of a route with RXNMapper and record its confidence.

Why this is here.  The retrosynthesis planner says *which bond* is made; it does
not say *which atom* makes it.  Imatinib's step 1 has two aniline nitrogens that
could both acylate, and nothing upstream in this pipeline decides between them.
RXNMapper is an independent model (attention-guided mapping from a transformer
trained on USPTO) that produces an explicit atom map, so the two nitrogens get
distinct map numbers and the report can show which one the mapping picked --
and how confident it was.

The confidence is the model's own number, reported as-is.  A low confidence is
not corrected or re-run: it is evidence about the step, and the report says so.

    pip install "rxnmapper[rdkit]"
    python3 atom_mapping.py --results runs/imatinib/results.json \\
        --out runs/imatinib/mapping

Known trap.  rxnmapper ships its ALBERT checkpoint inside the PyPI package in
the old (non-zipfile) torch format.  torch >= 2.6 defaults to
``weights_only=True`` and refuses to load it.  This script sets
``weights_only=False`` for that load.  The file is the package's own, installed
from PyPI alongside the code that loads it, so it carries the same trust as the
package itself -- this is not a way to load a checkpoint from elsewhere.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time


def _patch_torch_load() -> str:
    """Allow the package's own old-format checkpoint to load. Returns a note."""
    import torch

    original = torch.load

    def _load(*args, **kwargs):
        kwargs["weights_only"] = False
        return original(*args, **kwargs)

    torch.load = _load
    return (f"torch {torch.__version__}의 weights_only 기본값 때문에 "
            "rxnmapper 패키지에 들어 있는 구형 체크포인트가 열리지 않아, "
            "그 로드에 한해 weights_only=False로 열었다.")


def reacting_atoms(mapped_rxn: str) -> list[dict]:
    """Mapped atoms whose bonding changes across the arrow.

    This is what makes the mapping worth printing.  With both aniline nitrogens
    carrying distinct map numbers, the pair that changes neighbours names the
    one that actually reacted -- a regiochemical call nothing else in this
    pipeline makes.
    """
    from rdkit import Chem

    left, _, right = mapped_rxn.partition(">>")

    def neighbours(smiles: str) -> dict[int, tuple[str, frozenset]]:
        out: dict[int, tuple[str, frozenset]] = {}
        for part in smiles.split("."):
            mol = Chem.MolFromSmiles(part)
            if mol is None:
                continue
            for atom in mol.GetAtoms():
                n = atom.GetAtomMapNum()
                if not n:
                    continue
                out[n] = (atom.GetSymbol(),
                          frozenset(sorted(
                              nb.GetAtomMapNum() for nb in atom.GetNeighbors()
                              if nb.GetAtomMapNum())))
        return out

    before, after = neighbours(left), neighbours(right)
    changed = []
    for n, (sym, nbs) in sorted(before.items()):
        if n not in after:
            continue
        sym2, nbs2 = after[n]
        if nbs2 != nbs:
            changed.append({
                "map_num": n,
                "element": sym,
                "gained": sorted(nbs2 - nbs),
                "lost": sorted(nbs - nbs2),
            })
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--route", type=int, default=1,
                    help="원자매핑할 경로 순위 (기본 1)")
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    route = next((r for r in results.get("routes", [])
                  if r.get("rank") == args.route), None)
    if not route:
        print(f"경로 {args.route}가 results.json에 없다.", file=sys.stderr)
        return 2
    steps = route["steps"]
    rxns = [s["reaction_smiles"] for s in steps]

    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, "atom_mapping.json")

    try:
        note = _patch_torch_load()
        from rxnmapper import RXNMapper
    except ImportError as exc:
        # Not installed is a recorded fact, not a reason to invent a mapping.
        payload = {"_status": "미실행",
                   "_reason": f"rxnmapper를 가져오지 못했다: {exc}. "
                              'pip install "rxnmapper[rdkit]" 로 설치한다.',
                   "route": args.route, "steps": []}
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        print(f"미실행으로 기록했다 -> {out_path}", file=sys.stderr)
        return 1

    mapper = RXNMapper()
    t0 = time.time()
    mapped = mapper.get_attention_guided_atom_maps(rxns)
    elapsed = round(time.time() - t0, 2)

    rows = []
    for st, res in zip(steps, mapped):
        changed = reacting_atoms(res["mapped_rxn"])
        rows.append({
            "step": st["index"],
            "reaction": st["template_name"],
            "reaction_smiles": st["reaction_smiles"],
            "mapped_rxn": res["mapped_rxn"],
            "confidence": round(float(res["confidence"]), 4),
            "reacting_atoms": changed,
            "reacting_summary": ", ".join(
                f"{c['element']}{c['map_num']}"
                + (f" (+{'·'.join(str(x) for x in c['gained'])})" if c["gained"] else "")
                + (f" (-{'·'.join(str(x) for x in c['lost'])})" if c["lost"] else "")
                for c in changed) or "변화 없음",
        })
        print(f"  단계 {st['index']}  신뢰도 {rows[-1]['confidence']}")

    payload = {
        "_status": "실행함",
        "_what": ("RXNMapper(attention-guided atom mapping, USPTO 학습)로 경로의 "
                  "각 단계에 원자매핑을 붙인 결과. confidence는 모델이 낸 값을 "
                  "그대로 옮긴 것이며 이 보고서가 보정하지 않았다."),
        "_model": "rxnmapper (albert_heads_8_uspto_all_1310k, 패키지 동봉 체크포인트)",
        "_where": "보고서 생성 환경(작업 컨테이너), CPU",
        "_trap": note,
        "_trap2": ("체크포인트를 불러올 때 predictions.* 키 7개가 UNEXPECTED로 "
                   "보고된다. 매핑에 쓰는 것은 인코더이고 그 키들은 사전학습 "
                   "헤드라서 쓰이지 않는다."),
        "elapsed_s": elapsed,
        "route": args.route,
        "steps": rows,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    print(f"{len(rows)} steps -> {out_path} ({elapsed}초)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
