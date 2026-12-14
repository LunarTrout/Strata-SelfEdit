"""Replicate the workspace surface case with distinct measurement tags so several fresh pairs can be read.

Why this exists. Its leg variance looked hopeless for token claims, but paired savings may be far tighter; copies
need distinct cache identities to regenerate base legs. Prompt, fixtures and tests stay byte-identical.

Usage:  python tools/make-ws-tagged-manifest.py [--copies 4] [--tag-prefix ws1] [--output NAME.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "manifests" / "2048-move-workspace-fresh.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copies", type=int, default=4)
    parser.add_argument("--tag-prefix", default="ws1")
    parser.add_argument("--output", default="ws-tagged.json")
    options = parser.parse_args()

    original = json.loads(SOURCE.read_text(encoding="utf-8"))["groups"][0]["cases"][0]

    manifest = {
        "name": options.output.replace(".json", ""),
        "source": SOURCE.relative_to(ROOT).as_posix() + ", verbatim case with measurement tags",
        "promotion": "diagnostic",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 400000},
        "groups": [
            {
                "id": f"ws-g{index}",
                "defaults": {"driver": {"id": "workspace", "version": "1"}},
                "cases": [dict(original, id=f"regression-2048-move-ws-{index}", measurement_tag=f"{options.tag_prefix}-{index}")],
            }
            for index in range(options.copies)
        ],
    }
    out = ROOT / "trials" / "manifests" / options.output
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {options.copies} verbatim workspace copies, tags {options.tag_prefix}-0..{options.copies - 1}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
