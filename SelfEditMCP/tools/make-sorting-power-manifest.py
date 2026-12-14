"""Replicate word_sorting-0 several times in one manifest so token effects can be measured cheaply.

Why this exists. The case keeps a small standard deviation, so it is the only surface where pair counts for token
claims stay affordable; copying the bench case verbatim keeps the prompt and oracle unchanged.

Usage:  python tools/make-sorting-power-manifest.py [--copies 3] [--ceiling 8192] [--output NAME.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "bench" / "bbeh-hard.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copies", type=int, default=3)
    parser.add_argument("--ceiling", type=int, default=8192)
    parser.add_argument("--output", default="sorting-power.json")
    parser.add_argument("--tag-prefix", default="read", help="prefix for measurement tags so repeats get fresh legs")
    parser.add_argument("--wall", type=int, default=8192, help="per-leg ceiling; bench copies carry a small one that truncates")
    parser.add_argument("--case", default="word_sorting-0", help="bench case id to replicate verbatim")
    parser.add_argument("--source", default="bench/bbeh-hard.json", help="bench file containing the case")
    options = parser.parse_args()

    cases = [c for c in json.loads((ROOT / options.source).read_text(encoding="utf-8"))["cases"] if c.get("id") == options.case]
    if not cases:
        print(f"{options.case} not found in the bench file")
        return 1
    original = cases[0]

    # Mirror the structure of an accepted manifest: driver and grader live in group defaults.
    manifest = {
        "name": options.output.replace(".json", ""),
        "source": "bench/bbeh-hard.json (BIG-Bench Extra Hard, arXiv 2502.19187v2), word_sorting-0 verbatim",
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": options.copies * options.ceiling * 2},
        "groups": [
            {
                "id": f"sort-g{index}",
                "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "contains"}]},
                "cases": [{
                    "id": f"{options.case}-copy-{index}",
                    "case_key": f"{options.case}-copy-{index}",
                    "measurement_tag": f"{options.tag_prefix}-{index}",
                    "input": {"prompt": original["input"], "fresh_replay": True},
                    "oracle": {"answer": original["target"]},
                    "task": original.get("task"),
                    "max_tokens": options.wall,
                }],
            }
            for index in range(options.copies)
        ],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {options.copies} verbatim copies at ceiling {options.ceiling}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
