"""Count workspace legs whose transcript claims passing checks while the recorded verdict is not a pass.

Why this exists. One baseline reported 'all checks passed' and still failed on an independent oracle assertion. Knowing
how common that disagreement is says how much weight episode-internal verification can carry.

Usage:  python tools/count-self-check-disagreements.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAIM_RE = re.compile(r"all checks passed|checks passed", re.IGNORECASE)


def main() -> int:
    claimed_total = 0
    disagreements: list[tuple[str, str, str]] = []
    for result_path in sorted((ROOT / "trials").glob("*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        stored: dict[tuple[str, str], str] = {}
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            case_id = str(entry.get("case"))
            stored[(case_id, "base")] = str(entry.get("verdict") or "?")
            stored[(case_id, "candidate")] = str(entry.get("verdict") or "?")
        for leg_path in sorted(result_path.parent.glob("*.*.json")):
            if leg_path.name == "result.json":
                continue
            try:
                leg = json.loads(leg_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            content = str(leg.get("content") or "")
            if not CLAIM_RE.search(content):
                continue
            claimed_total += 1
            case_id = leg_path.stem.split(".")[0]
            suffix = leg_path.name[len(case_id) + 1:-len(".json")]
            verdict = stored.get((case_id, suffix), "-")
            if verdict in ("fail", "invalid", "error", "both_failed"):
                disagreements.append((result_path.parent.name[:8], case_id, verdict))

    print(f"legs claiming passing checks: {claimed_total}")
    print(f"of those, graded fail/invalid/error: {len(disagreements)}")
    for trial, case_id, verdict in disagreements[:12]:
        print(f"  {trial}  {case_id:<24} {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
