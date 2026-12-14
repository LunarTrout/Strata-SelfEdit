"""Audit how many recorded passing legs are duplicate observations rather than independent ones.

Usage:  python tools/audit-inventory-freshness.py CASE_SUBSTRING
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    needle = sys.argv[1] if len(sys.argv) > 1 else "boolean_expressions-0"
    seen: Counter[int] = Counter()
    passes = 0
    trials_with_passes: set[str] = set()
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8")) if False else __import__("json").loads(
                result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            case_id = str(entry.get("case", ""))
            if needle not in case_id or entry.get("verdict") not in ("pass", "tie"):
                continue
            leg = entry.get("base") or entry.get("candidate") or {}
            completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
            if not completion:
                continue
            passes += 1
            seen[completion] += 1
            trials_with_passes.add(result_path.parent.name[:8])

    repeats = sum(count - 1 for count in seen.values() if count > 1)
    print(f"{needle}: {passes} passing-or-tied legs across {len(trials_with_passes)} trials")
    print(f"   distinct completions {len(seen)}; repeated observations {repeats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
