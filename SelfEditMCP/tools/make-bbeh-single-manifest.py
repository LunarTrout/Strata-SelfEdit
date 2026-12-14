"""Emit a single-case paired manifest for one bbeh23 case.

Why this exists: the paired runner has now refuted three of the session's four quick_eval
wins (dyck_languages-0, boolean_expressions-0, zebra_puzzles-0) and the fourth, linguini-0,
came back both_failed.  So every win has to be re-checked in the harness that counts before
it is believed.  This script makes that re-check a one-liner per case instead of a hand-written
manifest per case.

The prompt and the oracle are copied from bench/bbeh23.json rather than retyped, so the
manifest keeps its provenance and an upstream change propagates.

Usage:  python tools/make-bbeh-single-manifest.py word_sorting-0
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh23.json"
OUT_DIR = ROOT / "trials" / "manifests"

# held_out per case: true when the editor has not seen the case as a regression.
HELD_OUT = {"linguini-0": True, "word_sorting-0": True}


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(f"usage: {Path(__file__).name} <case-id> [<case-id> ...]")

    data = json.loads(BENCH.read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in data["cases"]}

    for case_id in sys.argv[1:]:
        case = by_id.get(case_id)
        if case is None:
            raise SystemExit(f"{case_id} is not in {BENCH.name}")

        manifest = {
            "name": f"bbeh-single-{case_id}",
            # diagnostic, not capability: the capability criterion needs 2 wins and has blocked
            # linguini-0 twice ("criterion unreachable: 0 win(s), 1 case(s) left, need 2").
            "promotion": "diagnostic",
            "note": (
                f"Single-case paired package for {case_id}, so the win quick_eval reported for "
                "it can be re-checked in the harness that counts.  The paired runner has "
                "refuted three of the session's four quick_eval wins and returned both_failed "
                "on the fourth, so no win is believed until submit_trial reproduces it."
            ),
            "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
            "max_tokens": case.get("max_tokens") or 8192,
            "reasoning_effort": "max",
            "budget": {"max_total_tokens": 30000},
            "groups": [{
                "id": "bbeh_single",
                "defaults": {
                    "driver": {"id": "prompt", "version": "1"},
                    "graders": [{"id": "contains"}],
                },
                "cases": [{
                    "id": case_id,
                    "held_out": HELD_OUT.get(case_id, False),
                    "input": {"prompt": case["input"]},
                    "oracle": {"answer": case["target"]},
                    "max_tokens": case.get("max_tokens") or 8192,
                }],
            }],
        }

        out = OUT_DIR / f"bbeh-single-{case_id}.json"
        out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8")
        print(f"wrote {out.name}: oracle={ascii(case['target'])} "
              f"max_tokens={manifest['max_tokens']} held_out={HELD_OUT.get(case_id, False)} "
              f"prompt={len(case['input'])} chars")


if __name__ == "__main__":
    main()