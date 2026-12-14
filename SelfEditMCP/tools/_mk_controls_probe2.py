import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "bench/bbeh23.json", encoding="utf-8-sig"))
cs = {c["id"]: c for c in d["cases"]}

def case(cid, mt):
    c = cs[cid]
    return {"id": cid, "held_out": False, "max_tokens": mt,
            "input": {"prompt": c["input"]}, "oracle": {"answer": str(c["target"])},
            "graders": [{"id": "final_line"}], "driver": {"id": "prompt", "version": "1"},
            "reasoning_effort": "off", "regression": False}

ids = [("dyck_languages-0", 512), ("linguini-0", 1024), ("object_counting-0", 512),
       ("boolean_expressions-0", 1024), ("spatial_reasoning-0", 1024)]
bundle = {
    "name": "controls-probe-2",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic", "reasoning_effort": "off",
    "budget": {"max_total_tokens": 12000},
    "note": "Find a base-passing control among short cases; budget covers sum(max_tokens).",
    "groups": [{"id": "g0", "cases": [case(i, m) for i, m in ids]}],
}
out = ROOT / "trials/manifests/controls-probe-2.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, [(i, m) for i, m in ids])