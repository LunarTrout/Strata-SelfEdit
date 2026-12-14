"""List recent trials that ran on the current runtime and passed a case, for choosing a regression control.

Why this exists. A screening package was rejected because its regression case came from another trunk, so candidates
must be drawn from trials recorded on the runtime the editor actually serves.

Usage:  python tools/rank-current-runtime-passes.py [--limit 14]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=14)
    options = parser.parse_args()

    paths = sorted((ROOT / "trials").glob("*/result.json"), key=lambda path: path.stat().st_mtime)
    for path in paths[-options.limit:]:
        report = json.loads(path.read_text(encoding="utf-8"))
        identity = (report.get("summary") or {}).get("identity") or {}
        verdicts = [(row["case"], row["verdict"]) for row in report.get("baseline") or []]
        print(f"{path.parent.name[:12]} runtime={identity.get('trial_runtime')} model={identity.get('model')} {verdicts[:3]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
