"""Port Terminal-Bench rare-mineral-allocation with binary fixtures encoded as base64.

Provenance (EVALUATION.md): nothing invented. The instruction is copied from task.yaml and the oracle from
tests/test_outputs.py by the same helpers make-tb-manifest.py uses; p.npy and q.npy are read as bytes and
carried behind a 'b64:' prefix, which the workspace writer now decodes.

Usage:  python tools/make-rare-mineral-manifest.py
"""

from __future__ import annotations

import base64
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "rare-mineral-allocation"
OUT = ROOT / "trials" / "manifests" / "rare-mineral-portable.json"


def load_helpers():
    spec = importlib.util.spec_from_file_location("tb_manifest_helpers", ROOT / "tools" / "make-tb-manifest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    helper = load_helpers()
    instruction = helper.de_app(helper.instruction_of(helper.read_text(TASKS / "task.yaml")))
    tests = helper.tests_of(TASKS / "tests" / "test_outputs.py")

    # The Dockerfile places them at /app/p.npy and /app/q.npy from tests/, so the port reproduces that layout.
    fixtures = {}
    for name in ("p.npy", "q.npy"):
        raw = (TASKS / "tests" / name).read_bytes()
        fixtures[name] = "b64:" + base64.b64encode(raw).decode()

    case = {
        "id": "tb-rare-mineral",
        "tb_task": "rare-mineral-allocation",
        "held_out": True,
        "graders": [{"id": "workspace_tests"}],
        "input": {
            "task": instruction,
            "files": fixtures,
            "step_tokens": 6000,
            "max_steps": 24,
        },
        # fresh_replay belongs at CASE level; inside input the runner ignores it, which is exactly why
        # trial 1c1d459a reused the budget-cut leg (base_reused 1, tokens_spent 0) instead of re-running.
        "fresh_replay": True,
        "max_tokens": 48000,
        "oracle": {"tests_code": tests},
    }
    manifest = {
        # Packet budget is top level; without it the run stopped at the default 40 000 while this case alone
        # spent 114 151 (prompt tokens dominate), yielding a fail cut by budget rather than by reasoning.
        "budget": {"max_total_tokens": 300000},
        "reasoning_effort": "max",
        "name": "rare-mineral-portable",
        "promotion": "diagnostic",
        "note": ("One Terminal-Bench mathematics task ported with binary fixtures. Source: arXiv 2601.11868 "
                 "and github.com/harbor-framework/terminal-bench-1 original-tasks/rare-mineral-allocation."),
        # submit_trial rejected the first packet with 'every group needs a string id'.
        # The driver is declared in group defaults, mirrored from an accepted manifest; omitting it produced
        # 'case 0 needs a supported driver'.
        "groups": [{
            "id": "rare-mineral",
            "defaults": {"driver": {"id": "workspace", "version": "1"},
                         "graders": [{"id": "workspace_tests"}]},
            "cases": [case],
        }],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Verify equality against the sources rather than trusting the copy.
    check_instruction = instruction == helper.de_app(helper.instruction_of(helper.read_text(TASKS / "task.yaml")))
    check_tests = tests == helper.tests_of(TASKS / "tests" / "test_outputs.py")
    check_npy = all(fixtures[n] == "b64:" + base64.b64encode((TASKS / "tests" / n).read_bytes()).decode()
                    for n in fixtures)
    print(f"wrote {OUT}")
    print(f"  instruction chars={len(instruction)} verbatim={check_instruction}")
    print(f"  oracle chars={len(tests)} verbatim={check_tests}")
    print(f"  fixtures byte-exact={check_npy} "
          f"sizes={[len((TASKS / 'tests' / n).read_bytes()) for n in fixtures]}")
    print(f"  steps=24 ceiling=48000 fresh_replay=True held_out=True")
    return 0 if (check_instruction and check_tests and check_npy) else 1


if __name__ == "__main__":
    sys.exit(main())
