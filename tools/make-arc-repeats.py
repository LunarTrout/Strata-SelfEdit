"""Build a contract shaped ARC package: two identical repetitions of one failing example plus a passing control.

Why this exists. The executable contract asks for one real fork repeated identically under different ids with an
independent control case, graded by the official comparison copied from the training manifest.

Usage:  python tools/make-arc-repeats.py --source-manifest NAME.json --fail id --control id --output OUT.json
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-manifest", required=True)
    parser.add_argument("--fail", required=True)
    parser.add_argument("--control", required=True)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--output", default="arc-repeats.json")
    options = parser.parse_args()

    source = json.loads((ROOT / "trials" / "manifests" / options.source_manifest).read_text(encoding="utf-8"))
    cases = {case["id"]: case for group in source["groups"] for case in group["cases"]}
    if options.fail not in cases or options.control not in cases:
        print("requested ids missing from the source manifest")
        return 1

    repeats = []
    for index in range(options.repeats):
        clone = copy.deepcopy(cases[options.fail])
        clone["id"] = f"{options.fail}-r{index}"
        clone["case_key"] = f"{options.fail}-strict-{index}"
        clone["regression"] = False
        repeats.append(clone)

    control_case = copy.deepcopy(cases[options.control])
    control_case["id"] = f"{options.control}-control"
    control_case["case_key"] = f"{options.control}-control-key"
    control_case["regression"] = True
    repeats.append(control_case)

    manifest = {
        "name": options.output.replace(".json", ""),
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": sum(case.get("max_tokens", 30000) for case in repeats)},
        "groups": [{"id": "arc-g0", "cases": repeats}],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: 2 repetitions of {options.fail} plus control {options.control}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
