"""Measure the reasoning share of completion by finish reason.

Prediction: exhausted legs should spend nearly all tokens reasoning.

Usage:  python tools/reasoning-share-by-finish.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    groups: dict[str, list[float]] = defaultdict(list)
    for leg in sorted(ROOT.glob("trials/*/*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        usage = body.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        reasoning, completion = details.get("reasoning_tokens"), usage.get("completion_tokens")
        if isinstance(reasoning, int) and isinstance(completion, int) and completion > 0:
            groups[str(body.get("finish"))].append(reasoning / completion)
    summary = {key: dict(n=len(values), median_share=round(statistics.median(values), 3))
               for key, values in sorted(groups.items())}
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
