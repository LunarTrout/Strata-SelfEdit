"""Compare a cheap passing leg with an expensive one: what did the extra tokens buy?

Why this exists. The confirmed surface passed at 6 019 tokens in six steps and at 37 915 across seventeen, so the
difference is trajectory, not budget. Reading both transcripts names where the cost goes.

Usage:  python tools/compare-cheap-expensive-pass.py CHEAP_TRIAL EXPENSIVE_TRIAL CASE
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEP_RE = re.compile(r"^step (\d+): (.*)$")


def show(trial_id: str, case: str) -> None:
    path = ROOT / "trials" / trial_id / f"{case}.base.json"
    leg = json.loads(path.read_text(encoding="utf-8"))
    usage = leg.get("usage") or {}
    print(f"\n=== {trial_id[:8]}  completion={usage.get('completion_tokens')}  reasoning="
          f"{(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')}  elapsed={leg.get('elapsed_s')} s")
    for line in str(leg.get("content") or "").strip().splitlines():
        match = STEP_RE.match(line.strip())
        if match:
            print(f"  {match.group(1):>3}  {match.group(2)[:96]}")
    files = sorted((leg.get("files") or {}).keys())
    print(f"  final files: {files}")


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    show(sys.argv[1], sys.argv[3])
    show(sys.argv[2], sys.argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
