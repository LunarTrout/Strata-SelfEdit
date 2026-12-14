"""Print the order produced by failing candidate legs next to the expected order.

Why this exists. Presence of names alone cannot distinguish reordering from other faults; showing sequences does.

Usage:  python tools/show-actual-order.py TRIAL_ID [--limit 3]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ascii_safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    trial_id = args[0]
    limit = 3
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])

    pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
    pairs = json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []
    shown = 0
    for pair in pairs:
        graders = pair.get("candidate_graders") or []
        detail = next((str(g.get("detail") or "") for g in graders if not g.get("passed")), "")
        match = re.search(r"must contain '(\[[^']*\])'", detail)
        if not match or shown >= limit:
            continue
        expected = [w.strip() for w in match.group(1).strip("[]").split(",")]
        leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
        content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
        positions = sorted(((content.lower().find(n.lower()), n) for n in expected))
        produced = [n for _, n in positions if _ >= 0]
        print(f"expected : {ascii_safe(', '.join(expected))}")
        print(f"produced : {ascii_safe(', '.join(produced))}")
        print(f"same order: {produced == expected}")
        shown += 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
