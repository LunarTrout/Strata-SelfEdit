"""Compare one lost pair's two leg files so the reason for failure is visible, not just the verdict.

Usage:  python tools/diff-lost-pair-legs.py TRIAL_ID COPY_INDEX
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(trial_id: str, index: str, side: str) -> dict:
    path = ROOT / "trials" / trial_id / f"regression-2048-move-copy-{index}.{side}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def main() -> int:
    trial_id, index = sys.argv[1], sys.argv[2]
    for side in ("base", "candidate"):
        leg = load(trial_id, index, side)
        keys = sorted(leg.keys())
        answer = str(leg.get("answer") or leg.get("text") or leg.get("output") or "")
        print(f"-- {side}: keys {keys}")
        print(f"   completion {(leg.get('usage') or {}).get('completion_tokens')}")
        print(f"   verdict {leg.get('verdict') or leg.get('passed')} | detail {str(leg.get('detail') or leg.get('grader_detail') or '')[:200]}")
        print(f"   answer head: {answer[:300]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
