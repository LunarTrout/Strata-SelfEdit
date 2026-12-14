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
    "name": "contrast-paired-multistep-dyck",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic", "reasoning_effort": "off",
    "budget": {"max_total_tokens": 10000},
    "note": "Genuine-gap multistep (fail at wall 8192, trial 21d17c46) paired with base-passing dyck_languages-0 (pass, trial b5ba8a79) as harm control.",
    "groups": [{"id": "g0", "cases": [case("multistep_arithmetic-0", 4096), case("dyck_languages-0", 512, True)]}],
}
out = ROOT / "trials/manifests/contrast-paired-multistep-dyck.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, "targets:", bundle["groups"][0]["cases"][0]["oracle"]["answer"], "|", bundle["groups"][0]["cases"][1]["oracle"]["answer"])