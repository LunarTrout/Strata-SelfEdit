"""List every non-cached reading of one case with its reasoning total, ceiling and identity fields.

Why this exists. boolean_expressions-0 shows two distinct reasoning totals across nineteen readings; knowing which
configuration produced which tells whether the shift tracked a checkpoint change or an edit.

Usage:  python tools/dump-boolean-readings.py CASE
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    wanted = sys.argv[1] if len(sys.argv) > 1 else "boolean_expressions-0"
    rows = []
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        summary = result.get("summary") or {}
        identity = summary.get("identity") or {}
        runtime = str(identity.get("trial_runtime") or "?")[:8]
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            if entry.get("case") != wanted:
                continue
            for leg_name in ("base", "candidate"):
                leg = entry.get(leg_name)
                if not leg or leg.get("cached"):
                    continue
                usage = leg.get("usage") or {}
                completion = int(usage.get("completion_tokens") or 0)
                reasoning = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
                if not completion:
                    continue
                rows.append((runtime, entry.get("verdict") or summary.get("status") or "?", leg_name,
                             reasoning, completion, entry.get("group") or ""))

    print(f"{'runtime':<10}{'verdict':<12}{'leg':<11}{'reasoning':>10}{'completion':>12}")
    for runtime, verdict, leg_name, reasoning, completion, group in sorted(rows):
        print(f"{runtime:<10}{str(verdict)[:11]:<12}{leg_name:<11}{reasoning:>10}{completion:>12}")
    distinct = sorted({r[3] for r in rows})
    runtimes = sorted({r[0] for r in rows})
    print(f"\nreadings: {len(rows)}; distinct reasoning values: {distinct}; runtimes seen: {runtimes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
