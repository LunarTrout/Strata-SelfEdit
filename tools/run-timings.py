"""Report wall time per diagnostic run so scan costs can be planned instead of guessed.

Why this exists. Deciding between screening sites and a two-pair contrast fit needs the real cost of each kind of run.

Usage:  python tools/run-timings.py [--limit 8]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10)
    options = parser.parse_args()

    rows = []
    for path in (ROOT / "trials" / "projection").glob("*/output/result.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        started = None
        for key in ("started_at", "created_at"):
            if isinstance(data.get(key), str):
                try:
                    started = datetime.fromisoformat(data[key].replace("Z", "+00:00"))
                    break
                except ValueError:
                    continue
        log = path.parents[2] / "logs"
        rows.append((path.parents[1].name, len(data.get("results") or []), path.stat().st_mtime))
    rows.sort(key=lambda item: item[2])
    newest = rows[-options.limit:]
    base = newest[0][2]
    for run_id, arms, mtime in newest:
        print(f"{run_id[:12]} arms {arms} minutes_since_first {(mtime - base) / 60:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
