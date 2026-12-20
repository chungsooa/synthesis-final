# AiZynthFinder 출력(json.gz)에서 최상위 경로를 단계별 정방향 반응 SMILES로 뽑는다.
import gzip, json, sys

def load(p):
    with open(p, "rb") as fb:
        head = fb.read(2)
    op = gzip.open if head == b"\x1f\x8b" else open
    with op(p, "rt") as f:
        return json.load(f)

def find_trees(o):
    if isinstance(o, dict):
        if o.get("trees"):
            return o["trees"]
        for v in o.values():
            r = find_trees(v)
            if r:
                return r
    elif isinstance(o, list):
        if o and isinstance(o[0], dict) and o[0].get("type") == "mol":
            return o
        for v in o:
            r = find_trees(v)
            if r:
                return r
    return None

def walk(mol, depth, out):
    for rx in mol.get("children", []):
        kids = rx.get("children", [])
        meta = rx.get("metadata", {})
        out.append({
            "retrosynthetic_depth": depth,
            "forward_reaction_smiles": ".".join(k["smiles"] for k in kids) + ">>" + mol["smiles"],
            "supported_reaction_class": meta.get("classification"),
            "policy_probability": meta.get("policy_probability"),
            "reactants_in_stock": {k["smiles"]: k.get("in_stock") for k in kids},
        })
        for k in kids:
            walk(k, depth + 1, out)

src, dst = sys.argv[1], sys.argv[2]
trees = find_trees(load(src))
top = trees[0]
if isinstance(top, list):
    top = top[0]
steps = []
walk(top, 1, steps)
steps.sort(key=lambda s: -s["retrosynthetic_depth"])  # 정방향: 깊은 단계가 먼저
for i, s in enumerate(steps, 1):
    s["forward_step"] = i
json.dump(steps, open(dst, "w"), ensure_ascii=False, indent=2)
print("target:", top["smiles"])
for s in steps:
    print(s["forward_step"], s["supported_reaction_class"], s["policy_probability"])
    print("   ", s["forward_reaction_smiles"])
