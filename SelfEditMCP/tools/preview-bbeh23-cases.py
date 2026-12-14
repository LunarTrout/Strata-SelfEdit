"""Show which bench23 cases exist with their ceilings and prompt sizes, to pick a new measurement target.

Usage:  python tools/preview-bbeh23-cases.py [NAME_FILTER ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    filters = [f.lower() for f in sys.argv[1:]] or ["dyck", "hyperbaton", "linguini"]
    for name in ("bbeh23.json", "bbeh23b.json"):
        path = ROOT / "bench" / name
        if not path.is_file():
            print(f"{name}: missing")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        cases = data.get("cases") if isinstance(data, dict) else data
        for case in cases or []:
            case_id = str(case.get("id", ""))
            if not any(f in case_id.lower() for f in filters):
                continue
            prompt = str((case.get("input") or {}).get("prompt", "") if isinstance(case.get("input"), dict) else case.get("input", ""))
            print(f"{name}: {case_id} | max_tokens {case.get('max_tokens')} | prompt chars {len(prompt)} | "
                  f"keys {sorted(case.keys())[:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
