"""Build a contract shaped package for the rare mineral task: two identical repetitions plus one regression.

Why this exists. The executable contract asks for one real fork repeated identically under different ids, plus a
separate correct case, graded by workspace tests copied from the official task instead of invented criteria.

Usage:  python tools/make-rare-mineral-repeats.py --output NAME.json [--max-steps 20]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASK = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "rare-mineral-allocation"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="rare-mineral-repeats.json")
    parser.add_argument("--max-steps", type=int, default=20)
    options = parser.parse_args()

    instruction = (TASK / "task.yaml").read_text(encoding="utf-8")
    tests = (TASK / "tests" / "test_outputs.py").read_text(encoding="utf-8")

    group = {
        "id": "rare-g0",
        "defaults": {"driver": {"id": "pi_workspace", "version": "1"}},
        "cases": [
            {
                "id": f"rare-mineral-r{i}",
                "case_key": f"rare-mineral-{i}",
                "family": "terminal-bench-numeric-optimisation",
                "held_out": False,
                "regression": i == 2,
                "fresh_replay": True,
                "input": {"task": instruction},
                "task": instruction,
                "source": {
                    "dataset": "terminal-bench-1",
                    "id": "rare-mineral-allocation",
                    "revision": "clone",
                    "url": "https://github.com/laude-institute/terminal-bench",
                    "grader": "tests/test_outputs.py",
                },
                "max_tokens": 8000,
                "max_steps": options.max_steps,
                "reasoning_effort": "max",
                "oracle": {"tests_code": tests},
                "graders": [{"id": "workspace_tests"}],
            } for i in range(3)
        ],
    }
    manifest = {
        "name": options.output.replace(".json", ""),
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 3 * 8000},
        "groups": [group],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: instruction {len(instruction)} chars, tests {len(tests)} chars, 3 cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
