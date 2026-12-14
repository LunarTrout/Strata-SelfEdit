"""Report checkpoint runtime, ceiling and usage for archived survivor legs of given cases.

Why this exists. Survivors from the old checkpoint cannot be reproduced on the current model file, so knowing which
era each came from decides whether re-measuring them is worth episodes.

Usage:  python tools/show-survivor-configs.py TRIAL_PREFIX [TRIAL_PREFIX ...]
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for prefix in sys.argv[1:]:
        paths = glob.glob(str(ROOT / "trials" / (prefix + "*") / "result.json"))
        if not paths:
            print(f"{prefix}: no result.json")
            continue
        data = json.loads(Path(paths[0]).read_text(encoding="utf-8"))
        summary = data.get("summary") or {}
        identity = summary.get("identity") or {}
        plans = {item.get("case"): item.get("max_tokens")
                 for item in (summary.get("validation") or {}).get("plan") or []}
        entries = list(data.get("baseline") or []) + list(data.get("pairs") or [])
        print(f"{prefix} runtime={str(identity.get('trial_runtime'))[:8]} cases={len(entries)}")
        for entry in entries:
            case_id = entry.get("case")
            leg = entry.get("base") or entry.get("candidate") or {}
            usage = leg.get("usage") or {}
            print(f"   {case_id:<24} ceiling={plans.get(case_id)} verdict={entry.get('verdict')} "
                  f"completion={usage.get('completion_tokens')} cached={bool(leg.get('cached'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
