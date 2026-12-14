"""Emit one multi-case paired manifest for a leader-vs-bare resolution comparison.

Why this exists: the paired runner has now looked at six cases and produced zero wins and zero
losses -- four ties and two both_failed.  That is either strong evidence the rank-1 edits are
inert on BBEH, or evidence the paired runner is the wrong instrument.  Single-case ties cannot
separate those; a resolution percentage across several cases can.

The cases below are the six the leader TIED in the quick_eval screen (boardgame_qa-0,
disambiguation_qa-0, movie_recommendation-0, object_counting-0, time_arithmetic-0,
web_of_lies-0) plus word_sorting-0, the case the leader was expected to win and did not.  If
the leader holds resolution on its own ties and gains nothing on word_sorting-0, the edits are
inert.  If it moves resolution in either direction, the single-case ties were noise.

Prompts and oracles are copied from bench/bbeh23.json rather than retyped, so the manifest
keeps its provenance and an upstream change propagates.

Usage:  python tools/make-bbeh-multi-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh23.json"
OUT = ROOT / "trials" / "manifests" / "bbeh-leader-vs-bare.json"

# The leader's six quick_eval ties, plus the case it was expected to win.
CASES = [
    ("word_sorting-0", True, "expected win, got a tie against bare"),
    ("boardgame_qa-0", False, "leader tie in quick_eval"),
    ("disambiguation_qa-0", False, "leader tie in quick_eval"),
    ("movie_recommendation-0", False, "leader tie in quick_eval"),
    ("object_counting-0", False, "leader tie in quick_eval"),
    ("time_arithmetic-0", False, "leader tie in quick_eval"),
    ("web_of_lies-0", False, "leader tie in quick_eval"),
]


def main() -> None:
    data = json.loads(BENCH.read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in data["cases"]}

    cases = []
    for case_id, held_out, why in CASES:
        case = by_id.get(case_id)
        if case is None:
            raise SystemExit(f"{case_id} is not in {BENCH.name}")
        cases.append({
            "id": case_id,
            "why": why,
            "held_out": held_out,
            "input": {"prompt": case["input"]},
            "oracle": {"answer": case["target"]},
            "max_tokens": case.get("max_tokens") or 8192,
        })

    manifest = {
        "name": "bbeh-leader-vs-bare",
        # diagnostic, not capability: the capability criterion needs 2 wins and has blocked
        # cases twice with "criterion unreachable: 0 win(s), 1 case(s) left, need 2".
        "promotion": "diagnostic",
        "note": (
            "Leader 1121f762 against BARE on seven bbeh23 cases, so the comparison is a "
            "resolution percentage rather than seven single-case ties.  The paired runner has "
            "produced zero wins and zero losses across the six cases it has looked at; this "
            "package is what separates 'the rank-1 edits are inert on BBEH' from 'the paired "
            "runner is the wrong instrument'.\n"
            "\n"
            "The six tie cases are the ones the leader tied in quick_eval; word_sorting-0 is "
            "the case it was expected to win and did not.  Prompts and oracles are copied from "
            "bench/bbeh23.json, and the budget is the official 8192 ceiling."
        ),
        "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
        "max_tokens": 8192,
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 120000},
        "groups": [{
            "id": "bbeh_multi",
            "defaults": {
                "driver": {"id": "prompt", "version": "1"},
                "graders": [{"id": "contains"}],
            },
            "cases": cases,
        }],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for case in cases:
        print(f"  {case['id']:<24} oracle={ascii(case['oracle']['answer']):<14} "
              f"held_out={str(case['held_out']):<5} prompt={len(case['input']['prompt'])} chars")


if __name__ == "__main__":
    main()