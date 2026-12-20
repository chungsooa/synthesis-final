"""Offline retrosynthetic planner (template + best-first search).

Search
------
Best-first (priority queue) over partial routes.  A state is the multiset of
"open" intermediates that are not yet buyable.  Expanding a state applies every
template in `templates.TEMPLATES` to the most complex open molecule and pushes
the resulting child states.

Cost of a state = sum over steps of (1 - reliability) + 0.35 per open molecule
+ 0.8 * mean complexity of the open molecules.  Lower is better, so the queue
prefers short routes made of reliable, well-precedented disconnections that end
in simple fragments.

This is the same family of algorithm AiZynthFinder uses (it runs MCTS over a
neural expansion policy instead of a fixed template set).  The point of having
it here is reproducibility: it needs only `rdkit` and `rdchiral` from PyPI.
"""

from __future__ import annotations

import heapq
import itertools
from functools import lru_cache
from dataclasses import dataclass, field
from typing import Any, Iterable

from rdkit import Chem, RDLogger
from rdchiral.main import rdchiralRunText

try:  # package-relative when imported as part of the skill
    from .templates import TEMPLATES
    from .stock import complexity_smiles, is_buyable, stock_model_name
except ImportError:  # direct execution
    from templates import TEMPLATES  # type: ignore
    from stock import complexity_smiles, is_buyable, stock_model_name  # type: ignore

RDLogger.DisableLog("rdApp.*")

MAX_DEPTH_DEFAULT = 4
MAX_EXPANSIONS_DEFAULT = 4000


@lru_cache(maxsize=200_000)
def canon(smiles: str) -> str | None:
    mol = Chem.MolFromSmiles(smiles)
    return None if mol is None else Chem.MolToSmiles(mol)


@dataclass(frozen=True)
class Step:
    product: str
    reactants: tuple[str, ...]
    template_name: str
    rxn_class: str
    reliability: float
    note: str
    refs: str

    @property
    def rxn_smiles(self) -> str:
        return ".".join(self.reactants) + ">>" + self.product


@dataclass(order=True)
class _State:
    cost: float
    tiebreak: int
    open_mols: tuple[str, ...] = field(compare=False)
    steps: tuple[Step, ...] = field(compare=False)
    depth: int = field(compare=False, default=0)


def _state_cost(open_mols: Iterable[str], steps: Iterable[Step]) -> float:
    steps = list(steps)
    open_mols = list(open_mols)
    step_cost = 1.5 * sum(1.0 - s.reliability for s in steps) + 0.30 * len(steps)
    if steps:
        # a route is only as good as its weakest disconnection
        step_cost += 1.5 * (1.0 - min(s.reliability for s in steps))
    if open_mols:
        cs = [complexity_smiles(s) for s in open_mols]
        open_cost = 0.35 * len(open_mols) + 0.8 * (sum(cs) / len(cs))
    else:
        open_cost = 0.0
    return round(step_cost + open_cost, 4)


@lru_cache(maxsize=1)
def _product_patterns() -> list[tuple[dict[str, Any], Chem.Mol | None]]:
    """Pre-compile the product side of each retro template.

    `rdchiralRunText` costs ~15 ms per call, so running all 48 templates on
    every intermediate dominates the search.  A plain `HasSubstructMatch`
    against the product pattern is ~100x cheaper and rules out most templates
    before rdchiral is ever invoked.
    """
    compiled = []
    for tpl in TEMPLATES:
        patt = Chem.MolFromSmarts(tpl["smarts"].split(">>")[0])
        compiled.append((tpl, patt))
    return compiled


@lru_cache(maxsize=20_000)
def _expand(smiles: str) -> list[tuple[tuple[str, ...], dict[str, Any]]]:
    """Apply every applicable template to one molecule."""
    out: list[tuple[tuple[str, ...], dict[str, Any]]] = []
    seen: set[tuple[str, ...]] = set()
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return out
    for tpl, patt in _product_patterns():
        if patt is not None and not mol.HasSubstructMatch(patt):
            continue
        try:
            results = rdchiralRunText(tpl["smarts"], smiles)
        except Exception:  # noqa: BLE001 - malformed intermediates are common
            continue
        for res in results:
            parts: list[str] = []
            ok = True
            for frag in res.split("."):
                c = canon(frag)
                if c is None or not c:
                    ok = False
                    break
                parts.append(c)
            if not ok or not parts:
                continue
            key = tuple(sorted(parts))
            if key in seen:
                continue
            # reject no-ops and degenerate expansions
            if len(parts) == 1 and parts[0] == canon(smiles):
                continue
            seen.add(key)
            out.append((tuple(parts), tpl))
    return out


def plan(
    target_smiles: str,
    max_depth: int = MAX_DEPTH_DEFAULT,
    max_routes: int = 5,
    max_expansions: int = MAX_EXPANSIONS_DEFAULT,
) -> dict[str, Any]:
    """Search for retrosynthetic routes to `target_smiles`.

    Returns a dict with `routes` (best first) and `search` metadata.
    """
    target = canon(target_smiles)
    if target is None:
        raise ValueError(f"unparseable SMILES: {target_smiles!r}")

    counter = itertools.count()
    start_open = () if is_buyable(target) else (target,)
    queue: list[_State] = [
        _State(_state_cost(start_open, ()), next(counter), start_open, (), 0)
    ]
    routes: list[dict[str, Any]] = []
    seen_states: set[tuple[tuple[str, ...], int]] = set()
    expansions = 0
    exhausted = True

    while queue:
        state = heapq.heappop(queue)

        # Closed set is applied at pop time, not at push time.  Marking states
        # when they are pushed looks like a cheap win but it blocks a cheaper
        # route discovered later from ever reaching the same intermediate set,
        # which silently hid the literature routes for imatinib and osimertinib.
        state_key = (state.open_mols, state.depth)
        if state_key in seen_states:
            continue
        seen_states.add(state_key)

        if not state.open_mols:
            if state.steps and _is_consistent(target, state.steps):
                record = _route_record(target, state)
                if record["fingerprint"] not in {r["fingerprint"] for r in routes}:
                    routes.append(record)
                if len(routes) >= max_routes:
                    exhausted = False
                    break
            continue

        if state.depth >= max_depth or expansions >= max_expansions:
            if expansions >= max_expansions:
                exhausted = False
            continue

        # expand the most complex open molecule
        focus = max(state.open_mols, key=complexity_smiles)
        rest = tuple(m for m in state.open_mols if m != focus)
        expansions += 1

        for reactants, tpl in _expand(focus):
            new_open = tuple(sorted(set(rest) | {r for r in reactants if not is_buyable(r)}))
            step = Step(
                product=focus,
                reactants=reactants,
                template_name=tpl["name"],
                rxn_class=tpl["rxn_class"],
                reliability=tpl["reliability"],
                note=tpl["note"],
                refs=tpl["refs"],
            )
            new_steps = state.steps + (step,)
            heapq.heappush(
                queue,
                _State(
                    _state_cost(new_open, new_steps),
                    next(counter),
                    new_open,
                    new_steps,
                    state.depth + 1,
                ),
            )

    return {
        "target": target,
        "routes": routes,
        "search": {
            "engine": "offline-template-planner",
            "stock_model": stock_model_name(),
            "n_templates": len(TEMPLATES),
            "max_depth": max_depth,
            "expansions": expansions,
            "search_exhausted": exhausted,
            "solved": bool(routes),
        },
    }


def _is_consistent(target: str, steps: tuple[Step, ...]) -> bool:
    """Every step's product must be the target or a reactant of another step."""
    reactant_pool = {r for s in steps for r in s.reactants}
    products = [s.product for s in steps]
    if target not in products:
        return False
    if len(set(products)) != len(products):
        return False
    return all(p == target or p in reactant_pool for p in products)


def _topological_order(steps: list[Step]) -> list[Step]:
    """Order steps the way a chemist would run them.

    A step may be run once every one of its reactants is either a stock
    compound or the product of a step already run.  Reversing the search order
    is *not* enough: the search expands the most complex open molecule first,
    so convergent routes come out interleaved.
    """
    remaining = list(steps)
    produced: set[str] = set()
    ordered: list[Step] = []
    while remaining:
        ready = [
            s for s in remaining
            if all(r in produced or is_buyable(r) for r in s.reactants)
        ]
        if not ready:  # cycle or missing precursor - fall back to search order
            ordered.extend(reversed(remaining))
            break
        # run the cheapest-to-reach ready step first for a stable ordering
        ready.sort(key=lambda s: (-s.reliability, s.product))
        nxt = ready[0]
        ordered.append(nxt)
        produced.add(nxt.product)
        remaining.remove(nxt)
    return ordered


def _route_record(target: str, state: _State) -> dict[str, Any]:
    """Order steps forward (building blocks first) and collect metadata."""
    steps = list(state.steps)
    forward = _topological_order(steps)
    starting_materials = sorted(
        {r for s in steps for r in s.reactants if is_buyable(r)}
    )
    return {
        "target": target,
        "fingerprint": "|".join(sorted(s.rxn_smiles for s in steps)),
        "n_steps": len(steps),
        "score": state.cost,
        "confidence": round(
            sum(s.reliability for s in steps) / len(steps) if steps else 0.0, 3
        ),
        "starting_materials": starting_materials,
        "steps": [
            {
                "index": i + 1,
                "reaction_smiles": s.rxn_smiles,
                "product": s.product,
                "reactants": list(s.reactants),
                "template_name": s.template_name,
                "rxn_class": s.rxn_class,
                "template_reliability": s.reliability,
                "note": s.note,
                "refs": s.refs,
            }
            for i, s in enumerate(forward)
        ],
    }


if __name__ == "__main__":  # pragma: no cover
    import json
    import sys

    smi = sys.argv[1] if len(sys.argv) > 1 else "CC(=O)Nc1ccc(O)cc1"
    print(json.dumps(plan(smi, max_routes=3), indent=2)[:4000])
