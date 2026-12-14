"""Find training examples whose outputs extend by repeating rows, so a rule can be checked on another id.

Why this exists. The contract requires testing a prediction on a different source with the same operation instead of
tuning one example; this reads task files only and reports shape evidence without touching answers.

Usage:  python tools/rank-arc-row-repetition.py [--manifest NAME.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def repeats_rows(pair: dict) -> bool:
    rows = [tuple(row) for row in pair["input"]]
    out = [tuple(row) for row in pair["output"]]
    if len(out) <= len(rows):
        return False
    extra = out[len(rows):]
    known = {row: index for index, row in enumerate(rows)}
    return all(row in known for row in extra)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default="arc2-training-7-4-30000.json")
    options = parser.parse_args()

    manifest = json.loads((ROOT / "trials" / "manifests" / options.manifest).read_text(encoding="utf-8"))
    for case in manifest["groups"][0]["cases"]:
        task = json.loads(case["input"]["files"]["task.json"])
        train = task.get("train") or []
        flags = [repeats_rows(pair) for pair in train]
        sizes = [(len(pair["input"]), len(pair["output"])) for pair in train]
        print(f"{case['id']:<16} pairs {len(train)} repeats_rows {sum(flags)}/{len(flags)} shapes {sizes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
