import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "bench/bbeh23.json", encoding="utf-8-sig"))
cs = {c["id"]: c for c in d["cases"]}

def case(cid, mt, held=False):
    c = cs[cid]
    return {"id": cid, "held_out": held, "max_tokens": mt,
            "input": {"prompt": c["input"]}, "oracle": {"answer": str(c["target"])},
            "graders": [{"id": "final_line"}], "driver": {"id": "prompt", "version": "1"},
            "reasoning_effort": "off", "regression": False}

bundle = {
    "name": "gap-plus-passing-control",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic", "reasoning_effort": "off",
    "budget": {"max_total_tokens": 4000},
    "note": ("Reproducible failure boolean_expressions-0 (gold '(A)', base error '(E)', trial ea9fb12d) + separate passing control dyck_languages-0 (pass, trial b5ba8a79). Budget 4000 >= sum(max_tokens)=3584 x1.1."),
    "groups": [{"id": "g0", "cases": [case("boolean_expressions-0", 2048), case("dyck_languages-0", 1536, True)]}],
}
out = ROOT / "trials/manifests/gap-plus-passing-control.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, [(c["id"], c["max_tokens"], c["held_out"]) for c in bundle["groups"][0]["cases"]])