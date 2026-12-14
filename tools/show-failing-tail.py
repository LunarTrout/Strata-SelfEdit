"""Print the tail of a failing candidate answer so its format can be inspected directly.

Usage:  python tools/show-failing-tail.py TRIAL_ID [--chars 300]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ascii_safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    trial_id = args[0]
    chars = 300
    if "--chars" in sys.argv:
        chars = int(sys.argv[sys.argv.index("--chars") + 1])

    pairs = json.loads((ROOT / "trials" / trial_id / "pairs.partial.json").read_text(encoding="utf-8")).get("pairs") or []
    shown = 0
    for pair in pairs:
        graders = pair.get("candidate_graders") or []
        if all(g.get("passed") for g in graders) or not graders:
            continue
        leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
        content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
        print(f"-- {pair['case']} tail:")
        print(ascii_safe(content[-chars:]))
        shown += 1
        if shown >= 2:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())
