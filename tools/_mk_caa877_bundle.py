import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "bench/bbeh23.json", encoding="utf-8-sig"))
cs = {c["id"]: c for c in d["cases"]}
bundle = {
    "name": "caa877-heldout-two",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 4096,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 9000},
    "groups": [{
        "id": "g0",
        "defaults": {"driver": {"id": "prompt", "version": "1"}},
        "cases": [
            {"case_id": cs["hyperbaton-0"]["id"], "held_out": True,
             "input": {"prompt": cs["hyperbaton-0"]["input"]},
             "oracle": {"answer": str(cs["hyperbaton-0"]["target"])},
             "graders": [{"id": "final_line"}], "max_tokens": 4096},
            {"case_id": cs["temporal_sequence-0"]["id"], "held_out": False,
             "input": {"prompt": cs["temporal_sequence-0"]["input"]},
             "oracle": {"answer": str(cs["temporal_sequence-0"]["target"])},
             "graders": [{"id": "final_line"}], "max_tokens": 4096},
        ],
    }],
}
out = ROOT / "trials/manifests/caa877-heldout-two.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, "targets:", bundle["groups"][0]["cases"][0]["oracle"]["answer"], "|", bundle["groups"][0]["cases"][1]["oracle"]["answer"])