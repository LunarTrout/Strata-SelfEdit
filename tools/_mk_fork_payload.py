import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
man = json.load(open(ROOT / "trials/manifests/rare-mineral-cheap-capture-v2.json", encoding="utf-8-sig"))
tests = man["groups"][0]["cases"][0]["oracle"]["tests_code"]
print("tests_code len:", len(tests))
payload = {
    "trial_id": "7c135e22550269888ca929ee",
    "case_id": "tb-rare-mineral",
    "leg": "base",
    "checkpoint": 0,
    "event": "trial_workspace write solve.py",
    "max_steps": 3,
    "max_tokens": 9000,
    "reasoning_effort": "off",
    "adapter_id": "5a6aff41e98e67b37b6b1a3c",
    "branches": [
        {"id": "obs", "role": "observed", "graders": [{"id": "workspace_tests"}],
         "oracle": {"tests_code": tests}},
        {"id": "int", "role": "intervention", "graders": [{"id": "workspace_tests"}],
         "oracle": {"tests_code": tests}},
        {"id": "ctl", "role": "control", "graders": [{"id": "workspace_tests"}],
         "oracle": {"tests_code": tests}},
    ],
}
out = ROOT / "trials/logic-fork/fork-payload.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
print(out)