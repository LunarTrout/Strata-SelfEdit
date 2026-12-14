"""Show what each leg of a paired case wrote to its workspace, so divergence is read from artefacts.

Why this exists. Verdicts alone hide whether the edit changed reasoning or only the final file.

Usage:  python tools/diff-paired-answers.py TRIAL CASE [--chars 400]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def writes(leg: dict, chars: int) -> list[str]:
    """Collect file writes recorded inside the trajectory messages."""
    out: list[str] = []
    for blob in (leg.get("trajectory") or {}).get("message_blobs", {}).values():
        for block in blob.get("content") or []:
            if isinstance(block, dict) and block.get("type") == "toolResult":
                continue
            arguments = block.get("arguments") if isinstance(block, dict) else None
            if isinstance(arguments, dict) and "content" in arguments:
                out.append(str(arguments["content"])[:chars])
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial")
    parser.add_argument("case")
    parser.add_argument("--chars", type=int, default=300)
    options = parser.parse_args()

    for phase in ("base", "candidate"):
        path = ROOT / "trials" / options.trial / f"{options.case}.{phase}.json"
        leg = json.loads(path.read_text(encoding="utf-8"))
        entries = writes(leg, options.chars)
        print(f"{phase}: steps {leg.get('steps')} writes {len(entries)}")
        for text in entries[:2]:
            print(f"   {text.encode('ascii', 'replace').decode()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
