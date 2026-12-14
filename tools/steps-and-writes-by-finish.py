"""Summarise steps and writes per finish reason across recorded legs.

Prediction: longer deliberation should accompany more steps and more writes.

Usage:  python tools/steps-and-writes-by-finish.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    groups: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for leg in sorted(ROOT.glob("trials/*/*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        steps = body.get("steps")
        if not isinstance(steps, int):
            continue
        writes = sum(1 for event in (body.get("events") or [])
                     if ((event.get("action") or {}).get("args") or {}).get("op") == "write")
        groups[str(body.get("finish"))].append((steps, writes))
    summary = {key: dict(n=len(values), median_steps=statistics.median([a for a, _ in values]),
                         median_writes=statistics.median([b for _, b in values]))
               for key, values in sorted(groups.items())}
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
