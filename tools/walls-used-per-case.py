"""Group every trial leg by the ceiling it actually ran under, so inventory claims can be checked for comparability.

Usage:  python tools/walls-used-per-case.py [CASE_SUBSTRING]
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    needle = sys.argv[1] if len(sys.argv) > 1 else "word_sorting"
    walls: dict[int, list[str]] = defaultdict(list)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        trial_id = result_path.parent.name[:8]
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            case_id = str(entry.get("case", ""))
            if needle not in case_id:
                continue
            for leg_name in ("base", "candidate"):
                leg = entry.get(leg_name)
                if not leg:
                    continue
                completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
                walls[completion].append(f"{trial_id}:{entry.get('verdict', '?')}")
    totals = [wall for wall in walls for _ in walls[wall]]
    if totals:
        print(f"case filter '{needle}': {len(totals)} legs, completion min {min(totals)} median "
              f"{sorted(totals)[len(totals) // 2]} max {max(totals)}")
    else:
        print(f"case filter '{needle}': no legs found")
    for wall in sorted(walls)[:12]:
        print(f"   {wall:>6} -> {len(walls[wall]):>3} legs: {', '.join(walls[wall][:5])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
