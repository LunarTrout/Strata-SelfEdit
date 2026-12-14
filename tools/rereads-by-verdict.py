"""Count repeated task reads per leg grouped by verdict.

Prediction: passing legs should re-read the task less often than failing ones.

Usage:  python tools/rereads-by-verdict.py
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
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        document = json.loads(result_path.read_text(encoding="utf-8"))
        verdicts = {}
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        folder = result_path.parent
        for leg in sorted(folder.glob("*.base.json")):
            case = leg.name[: -len(".base.json")]
            body = json.loads(leg.read_text(encoding="utf-8"))
            events = [((event.get("action") or {}).get("args") or {}) for event in (body.get("events") or [])]
            reads = sum(1 for args in events if "task" in str(args.get("path", "")))
            groups[str(verdicts.get(case))].append((reads, len(events)))
    print(json.dumps({k: dict(n=len(v), median_task_reads=statistics.median([a for a, _ in v]),
                              median_events=statistics.median([b for _, b in v]))
                      for k, v in sorted(groups.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
