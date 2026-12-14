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
    "name": "verdict-contrast-dyck-linguini",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic", "reasoning_effort": "off",
    "budget": {"max_total_tokens": 20000},
    "note": ("Create verdict contrast: dyck_languages-0 base PASS (trial b5ba8a79, spend 493) with wall 1024 >=2x; "
             "linguini-0 base FAIL (spend 616) as paired leg. Adapter 5a6aff41 is non-exhausted (multi-pair, diff_norm 0.398)."),
    "groups": [{"id": "g0", "cases": [case("dyck_languages-0", 1024, True), case("linguini-0", 1024)]}],
}
out = ROOT / "trials/manifests/verdict-contrast-dyck-linguini.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, [(c["id"], c["max_tokens"], c["held_out"]) for c in bundle["groups"][0]["cases"]])