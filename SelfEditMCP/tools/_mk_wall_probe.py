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
    "name": "multistep-wall-probe",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic",
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 12000},
    "note": "Raise wall for multistep_arithmetic-0 (truncated at 2048 in trial 20c19e16) to separate budget artefact from genuine capability gap; sarc/nycc as stable-fail controls.",
    "groups": [{"id": "g0", "cases": [
        case("multistep_arithmetic-0", 8192),
        case("sarc_triples-0", 512),
        case("nycc-0", 1024),
    ]}],
}
out = ROOT / "trials/manifests/multistep-wall-probe.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, "targets:", [bundle["groups"][0]["cases"][i]["oracle"]["answer"] for i in range(3)])