"""Replicate the prompt-driven regression case with distinct tags to check it grades consistently.

Usage:  python tools/make-core-tagged-manifest.py [--copies 4] [--tag-prefix core1] [--output NAME.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "regressions" / "core.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copies", type=int, default=4)
    parser.add_argument("--tag-prefix", default="core1")
    parser.add_argument("--output", default="core-tagged.json")
    parser.add_argument("--budget", type=int, default=40000)
    parser.add_argument("--wall", type=int, default=0, help="per-leg ceiling override; zero keeps the case value")
    options = parser.parse_args()

    original = json.loads(SOURCE.read_text(encoding="utf-8"))["cases"][0]

    manifest = {
        "name": options.output.replace(".json", ""),
        "source": SOURCE.relative_to(ROOT).as_posix() + ", verbatim case with measurement tags",
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": options.budget},
        "groups": [
            {
                "id": f"core-g{index}",
                "defaults": {"driver": {"id": original["driver"]["id"], "version": original["driver"]["version"]}},
                "cases": [dict(original, id=f"{original['id']}-copy-{index}", measurement_tag=f"{options.tag_prefix}-{index}",
                               **({"max_tokens": options.wall} if options.wall else {}))],
            }
            for index in range(options.copies)
        ],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {options.copies} copies of {original['id']} with tags {options.tag_prefix}-*")
    return 0


if __name__ == "__main__":
    sys.exit(main())
