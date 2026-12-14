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
    "name": "contrast-controls-probe",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic",
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 6000},
    "note": "Find base-passing controls (short cases) to pair with genuine-gap multistep_arithmetic-0 (fail at wall 8192, trial 21d17c46).",
    "groups": [{"id": "g0", "cases": [
        case("boardgame_qa-0", 1024),
        case("temporal_sequence-0", 1024),
        case("dyck_languages-0", 512),
    ]}],
}
out = ROOT / "trials/manifests/contrast-controls-probe.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, [bundle["groups"][0]["cases"][i]["oracle"]["answer"] for i in range(3)])