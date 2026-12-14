"""Print the answer tail and grader detail of failing legs in a baseline run.

Usage:  python tools/show-failing-leg.py TRIAL_ID [--chars 600]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial")
    parser.add_argument("--chars", type=int, default=600)
    options = parser.parse_args()

    data = json.loads((ROOT / "trials" / options.trial / "result.json").read_text(encoding="utf-8"))
    for leg in data.get("baseline") or []:
        if leg.get("verdict") == "pass":
            continue
        body = (leg.get("base") or {}).get("content") or ""
        graders = leg.get("graders") or []
        detail = "; ".join(str(g.get("detail")) for g in graders)
        print(f"case {leg.get('case')} verdict {leg.get('verdict')}")
        print(f"grader detail: {detail}")
        tail = body[-options.chars:]
        print("tail: ..." + tail.encode("ascii", "replace").decode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
