"""Compare reasoning length within the same source task across verdicts.

Prediction: if length merely tracks difficulty, medians should be similar inside one task.

Usage:  python tools/reasoning-length-within-task.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            document = json.loads(result_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        folder = result_path.parent
        cases = {}
        for leg in sorted(folder.glob("*.base.json")):
            body = json.loads(leg.read_text(encoding="utf-8"))
            files = body.get("files") or {}
            task = files.get("task.json")
            if isinstance(task, str):
                cases[leg.name[: -len(".base.json")]] = statistics.fingerprint(task) if hasattr(statistics, "fingerprint") else hash(task)
        verdicts = {}
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        for case, key in cases.items():
            leg = folder / f"{case}.base.json"
            body = json.loads(leg.read_text(encoding="utf-8"))
            details = (body.get("usage") or {}).get("completion_tokens_details") or {}
            reasoning = details.get("reasoning_tokens")
            if reasoning:
                groups[(str(key), str(verdicts.get(case)))].append(int(reasoning))
    rows = []
    for (key, verdict), values in sorted(groups.items()):
        rows.append((key[:12], verdict, len(values), int(statistics.median(values))))
    print(json.dumps(rows[:20], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
