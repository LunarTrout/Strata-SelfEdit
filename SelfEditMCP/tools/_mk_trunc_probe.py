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

bundle = {
    "name": "truncation-vs-gap-probe",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "promotion": "diagnostic", "reasoning_effort": "off",
    "budget": {"max_total_tokens": 6000},
    "note": ("object_counting-0 (gold '2301') and boolean_expressions-0 (gold '(A)') truncated at wall 512/1024 in trial b5ba8a79; raise walls to 2048 to separate genuine gap from truncation artifact."),
    "groups": [{"id": "g0", "cases": [case("object_counting-0", 2048), case("boolean_expressions-0", 2048)]}],
}
out = ROOT / "trials/manifests/truncation-vs-gap-probe.json"
out.write_text(json.dumps(bundle, indent=1), encoding="utf-8")
print(out, [(c["id"], c["max_tokens"]) for c in bundle["groups"][0]["cases"]])