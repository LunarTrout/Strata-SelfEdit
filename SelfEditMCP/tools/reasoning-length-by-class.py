"""Compare reasoning length between content failures and passing legs.

Prediction: content failures should show longer reasoning than passes if deliberation length matters.

Usage:  python tools/reasoning-length-by-class.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    groups: dict[str, list[int]] = defaultdict(list)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            document = json.loads(result_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        verdicts = {}
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        folder = result_path.parent
        for leg in sorted(folder.glob("*.base.json")):
            case = leg.name[: -len(".base.json")]
            body = json.loads(leg.read_text(encoding="utf-8"))
            usage = body.get("usage") or {}
            details = usage.get("completion_tokens_details") or {}
            reasoning = details.get("reasoning_tokens")
            if not reasoning:
                continue
            groups[str(verdicts.get(case))].append(int(reasoning))
    print(json.dumps({k: dict(n=len(v), median=statistics.median(v), mean=int(statistics.mean(v))) for k, v in sorted(groups.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
