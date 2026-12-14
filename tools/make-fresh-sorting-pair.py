"""Copy the sorting pair manifest with fresh legs at case level, so baselines are regenerated rather than reused.

Why this exists. The pairing against word_sorting-1 used cached baselines, and cached verdicts flip on re-measurement
for this case; forcing fresh legs makes the comparison count.

Usage:  python tools/make-fresh-sorting-pair.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "trials" / "manifests" / "sorting-target-guard.json"
OUT = ROOT / "trials" / "manifests" / "sorting-pair-fresh.json"


def main() -> int:
    manifest = json.loads(SRC.read_text(encoding="utf-8"))
    for group in manifest["groups"]:
        for case in group["cases"]:
            case["fresh_replay"] = True  # runner reads this at case level only
    manifest["name"] = "sorting-pair-fresh"
    manifest["note"] = ("Sorting pair with fresh legs; definitions verbatim from sorting-target-guard.json.")
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    kept = json.loads(OUT.read_text(encoding="utf-8"))
    print(f"wrote {OUT}")
    for case in kept["groups"][0]["cases"]:
        print(f"  {case['id']:<20} ceiling={case.get('max_tokens')} fresh={case.get('fresh_replay')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
