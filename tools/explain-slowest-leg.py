"""Explain the slowest leg of a case by reading its transcript for timeouts and shell work.

Usage:  python tools/explain-slowest-leg.py CASE
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    case_id = sys.argv[1] if len(sys.argv) > 1 else "tb-dna-assembly"
    worst = None
    for path in sorted((ROOT / "trials").glob(f"*/{case_id}.base.json")):
        try:
            leg = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        elapsed = float(leg.get("elapsed_s") or 0)
        completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
        if elapsed > 1 and completion:
            ratio = elapsed / completion
            if worst is None or ratio > worst[0]:
                worst = (ratio, path, elapsed, completion)
    if worst is None:
        print(f"{case_id}: no timed legs")
        return 1

    ratio, path, elapsed, completion = worst
    leg = json.loads(path.read_text(encoding="utf-8"))
    content = str(leg.get("content") or "")
    lines = [line for line in content.strip().splitlines() if line.strip().startswith("step ")]
    print(f"{case_id}: slowest {ratio:.1f} s per token ({elapsed:.0f} s, {completion} tokens) -> {path.parent.name[:8]}")
    print(f"  'timed out' mentions: {content.count('timed out')}")
    print(f"  run_shell steps: {sum(1 for line in lines if 'run_shell' in line)} of {len(lines)}")
    for line in lines[:6]:
        print(f"    {line[:104]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
