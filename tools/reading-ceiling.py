"""Show the per-reading token ceiling alongside each observation, so cheap readings can be checked for truncation.

Why this exists. The cross-checkpoint table reported web_of_lies-0 at a mean of 346 tokens under the old serve
against 3 063 under the new one — a nine-fold gap that is suspicious enough to deserve a cause. BBEH packets
carry deliberately small ceilings (bbeh-hard uses 500 for this case), and a leg cut by its ceiling looks
cheap without being informative. This tool prints, for one case, every non-cached base reading with the max_tokens
that governed it, so a distribution can be split by ceiling before any comparison is drawn.

Usage:  python tools/reading-ceiling.py CASE_ID
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    case_id = sys.argv[1] if len(sys.argv) > 1 else "web_of_lies-0"
    rows = []
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "")[:8]
        plan = {(p.get("case")): p for p in ((result.get("validation") or {}).get("plan") or [])}
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            if str(entry.get("case")) != case_id:
                continue
            leg = entry.get("base")
            if not leg or leg.get("cached"):
                continue
            usage = leg.get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            if not completion:
                continue
            params = plan.get(case_id) or {}
            ceiling = int(params.get("max_tokens") or (entry.get("params") or {}).get("max_tokens") or 0)
            rows.append((runtime, result_path.parent.name[:8], completion, ceiling,
                         bool(entry.get("regression"))))

    print(f"{'serve':<10} {'trial':<9} {'completion':>11} {'ceiling':>8} {'at_ceiling?':>12}")
    print("-" * 54)
    for runtime, trial, completion, ceiling, _reg in sorted(rows):
        serve = "old" if runtime == "a3026f1d" else "new" if runtime == "382dc046" else runtime
        flag = "YES" if ceiling and completion >= ceiling else ""
        print(f"{serve:<10} {trial:<9} {completion:>11} {ceiling:>8} {flag:>12}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
