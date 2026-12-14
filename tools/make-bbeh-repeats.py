"""Build a contract shaped BBEH package: two identical repetitions plus one regression, graded by exact answer.

Why this exists. The executable contract bans contains and asks for strict criteria, so verbatim targets copied from
the bench file become the oracle instead of substring matching.

Usage:  python tools/make-bbeh-repeats.py --case id@bench-file --output NAME.json [--wall 16384]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, help="id@bench-file")
    parser.add_argument("--output", default="bbeh-repeats.json")
    parser.add_argument("--wall", type=int, default=16384)
    options = parser.parse_args()

    case_id, bench_file = options.case.split("@", 1)
    candidates = [ROOT / bench_file, ROOT / "bench" / bench_file]
    source = next((path for path in candidates if path.exists()), None)
    if source is None:
        raise SystemExit(f"bench file not found: {bench_file}")
    data = json.loads(source.read_text(encoding="utf-8"))
    match = [c for c in data["cases"] if c.get("id") == case_id]
    if not match:
        print(f"{case_id} missing from {bench_file}")
        return 1
    original = match[0]

    cases = []
    for index in range(3):
        cases.append({
            "id": f"{case_id}-r{index}",
            "case_key": f"{case_id}-strict-{index}",
            "family": "bbeh",
            "held_out": False,
            "regression": index == 2,
            "fresh_replay": True,
            "input": {"prompt": original["input"]},
            "source": {
                "dataset": "BIG-Bench Extra Hard",
                "id": case_id,
                "revision": "arXiv 2502.19187v2",
                "url": "https://arxiv.org/abs/2502.19187",
                "grader": "exact answer from bench target",
            },
            "oracle": {"answer": original["target"]},
            "task": original.get("task"),
            "max_tokens": options.wall,
            "reasoning_effort": "max",
            "graders": [{"id": "exact_answer"}],
        })

    manifest = {
        "name": options.output.replace(".json", ""),
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 3 * options.wall},
        "groups": [{
            "id": "bbeh-g0",
            "defaults": {"driver": {"id": "prompt", "version": "1"}},
            "cases": cases,
        }],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: 3 cases, wall {options.wall}, target length {len(str(original['target']))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
