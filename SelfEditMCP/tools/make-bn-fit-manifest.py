"""Port Terminal-Bench bn-fit-modify with its instruction and oracle copied verbatim.

Shape mirrors an accepted manifest: group id, defaults carrying the driver, top-level budget, fresh_replay at case
level (all four were paid for as refusals earlier). Its deliverable is named so the hint can ask for it once.

Usage:  python tools/make-bn-fit-manifest.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASK_DIR = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "bn-fit-modify"
OUT = ROOT / "trials" / "manifests" / "bn-fit-portable.json"


def load_helpers():
    spec = importlib.util.spec_from_file_location("tb_manifest_helpers", ROOT / "tools" / "make-tb-manifest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    helper = load_helpers()
    instruction = helper.de_app(helper.instruction_of(helper.read_text(TASK_DIR / "task.yaml")))
    tests = helper.tests_of(TASK_DIR / "tests" / "test_outputs.py")

    case = {
        "id": "tb-bn-fit",
        "tb_task": "bn-fit-modify",
        "held_out": True,
        "graders": [{"id": "workspace_tests"}],
        "input": {"task": instruction, "files": {}, "step_tokens": 6000, "max_steps": 24,
                  "deliverable": "learned_dag.csv"},
        "fresh_replay": True,
        "max_tokens": 48000,
        "oracle": {"tests_code": tests},
    }
    manifest = {
        "name": "bn-fit-portable",
        "promotion": "diagnostic",
        "budget": {"max_total_tokens": 300000},
        "reasoning_effort": "max",
        "note": ("Bayesian-network fitting task ported verbatim; deliverable named so the hint applies. "
                 "Needs pandas and scipy.stats.kstest, both installed here."),
        "groups": [{"id": "bn-fit",
                    "defaults": {"driver": {"id": "workspace", "version": "1"},
                                 "graders": [{"id": "workspace_tests"}]},
                    "cases": [case]}],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    kept = json.loads(OUT.read_text(encoding="utf-8"))["groups"][0]["cases"][0]
    print(f"wrote {OUT}")
    print(f"  instruction chars={len(instruction)} verbatim={instruction == case['input']['task']}")
    print(f"  oracle chars={len(tests)} verbatim={tests == kept['oracle']['tests_code']}")
    print(f"  deliverable={kept['input']['deliverable']} fresh at case level={kept.get('fresh_replay')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
