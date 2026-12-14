"""Print usage and timing for specific trials so cost can be attributed to context rather than generation.

Usage:  python tools/show-leg-usage.py TRIAL [TRIAL ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for trial in sys.argv[1:]:
        # Trial directories carry full identifiers, so prefixes must be expanded rather than joined.
        legs = sorted(ROOT.glob(f"trials/{trial}*/*.base.json")) if "*" not in trial else sorted(
            (ROOT / "trials" / trial).glob("*.base.json"))
        if not legs:
            print(f"{trial}: no leg artifacts")
            continue
        for leg_path in legs:
            try:
                leg = json.loads(leg_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            usage = leg.get("usage") or {}
            lines = [line for line in str(leg.get("content") or "").strip().splitlines()
                     if line.strip().startswith("step ")]
            print(f"{trial[:8]} {leg_path.stem:<24} elapsed={leg.get('elapsed_s')} "
                  f"prompt={usage.get('prompt_tokens')} completion={usage.get('completion_tokens')} "
                  f"reasoning={(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')} steps={len(lines)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
