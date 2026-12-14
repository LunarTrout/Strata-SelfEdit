"""List trials whose workspace 2048 legs failed, with the failing side and reason.

Usage:  python tools/find-ws-failing-trials.py [CASE_SUBSTRING]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    needle = sys.argv[1] if len(sys.argv) > 1 else "2048-move-ws"
    matched = 0
    for path in sorted((ROOT / "trials").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        pairs = data.get("pairs") if isinstance(data, dict) else None
        for pair in pairs or []:
            case = str(pair.get("case", ""))
            if needle not in case:
                continue
            matched += 1
            verdict = pair.get("verdict")
            base_reason = (pair.get("base") or {}).get("reason") if isinstance(pair.get("base"), dict) else None
            cand_reason = (pair.get("candidate") or {}).get("reason") if isinstance(pair.get("candidate"), dict) else None
            print(f"{path.stem[:12]} {case:<28} {str(verdict):<14} base={base_reason} candidate={cand_reason}")
    print(f"scanned trials, matches {matched} for needle {needle!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
