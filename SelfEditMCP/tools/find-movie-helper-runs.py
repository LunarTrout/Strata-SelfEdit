"""Locate recorded movie-helper legs and the manifest that supplied them, for reuse or replication.

Usage:  python tools/find-movie-helper-runs.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    hits = []
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            if "movie" not in str(entry.get("case", "")):
                continue
            leg = entry.get("base") or entry.get("candidate") or {}
            completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
            hits.append((result_path.parent.name[:8], entry.get("case"), entry.get("verdict"), completion))
    print(f"movie legs: {len(hits)}")
    for row in hits[:10]:
        print("  ", row)

    for manifest_path in sorted(ROOT.glob("trials/manifests/*.json")):
        text = manifest_path.read_text(encoding="utf-8")
        if "movie" in text:
            print(f"manifest mentioning movie: {manifest_path.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
