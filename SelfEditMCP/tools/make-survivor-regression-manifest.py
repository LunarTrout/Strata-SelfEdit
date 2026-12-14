"""Re-measure the two judgable BBEH surfaces after today's driver changes.

Why this exists. The parse fix (tool over premature final), the no-op write hint and base64 fixtures all landed in
workspace_driver/trials_runner paths since these cases were last read; a surface that quietly broke would invalidate
every comparison built on it. Definitions are copied verbatim from an accepted manifest, fresh legs at case level.

Usage:  python tools/make-survivor-regression-manifest.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "trials" / "manifests" / "bbeh-baseline-new-checkpoint.json"
OUT = ROOT / "trials" / "manifests" / "survivors-regression-after-driver.json"
WANTED = ("boolean_expressions-0", "word_sorting-0")


def main() -> int:
    source = json.loads(SRC.read_text(encoding="utf-8"))
    defaults = source["groups"][0].get("defaults") or {}
    cases = []
    for group in source["groups"]:
        for case in group["cases"]:
            if case["id"] in WANTED:
                case = dict(case)
                case["fresh_replay"] = True  # runner reads this at case level only
                cases.append(case)
    found = sorted(case["id"] for case in cases)
    if found != sorted(WANTED):
        raise SystemExit(f"missing surfaces: {sorted(set(WANTED) - set(found))}")

    manifest = {
        "name": "survivors-regression-after-driver",
        "promotion": "diagnostic",
        "budget": {"max_total_tokens": 300000},
        "reasoning_effort": source.get("reasoning_effort") or "max",
        "note": ("Both judgable surfaces re-read after the driver changes; definitions verbatim from "
                 "bbeh-baseline-new-checkpoint.json."),
        "groups": [{"id": "survivors", "defaults": defaults, "cases": cases}],
    }
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    kept = json.loads(OUT.read_text(encoding="utf-8"))["groups"][0]["cases"]
    print(f"wrote {OUT}")
    for case in kept:
        print(f"  {case['id']:<24} ceiling={case.get('max_tokens')} fresh={case.get('fresh_replay')} "
              f"prompt_chars={len(case['input'].get('prompt') or '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
