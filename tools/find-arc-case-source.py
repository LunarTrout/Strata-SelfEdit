"""Locate the manifest that supplied each tiny arc case, by reading trial results.

Why this exists. Package building needs the source manifest name for those identifiers.

Usage:  python tools/find-arc-case-source.py <case_id> [case_id ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    wanted = set(sys.argv[1:])
    seen: dict[str, set[str]] = {key: set() for key in wanted}
    for path in sorted((ROOT / "trials").glob("*/result.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        names = {str(entry.get("case")) for entry in (document.get("cases") or [])}
        for key in wanted & names:
            seen[key].add(path.parent.name[:12])
    print(json.dumps({key: sorted(values)[:6] for key, values in seen.items()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
