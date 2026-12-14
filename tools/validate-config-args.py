"""Check a lease config's argument list: every flag with a value keeps its pair, booleans stand alone.

Why this exists. Inserting a boolean between a pair and its value would silently reassign that value; a validator
catches the shape before anything launches.

Usage:  python tools/validate-config-args.py CONFIG.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Flags the engine's help shows without a value.
BOOLEAN_FLAGS = {"--expert-cache-per-layer", "--serve", "--no-hit-poke"}


def main() -> int:
    path = ROOT / sys.argv[1] if len(sys.argv) > 1 else ROOT / "lease-server" / "config-l15-p8085.json"
    args = json.loads(path.read_text(encoding="utf-8")).get("args") or []
    problems: list[str] = []
    dangling: list[str] = []
    for index, token in enumerate(args):
        if not token.startswith("--"):
            continue
        is_last = index == len(args) - 1
        if is_last:
            (dangling if token in BOOLEAN_FLAGS else problems).append(
                f"trailing {token} {'(boolean, expected)' if token in BOOLEAN_FLAGS else '(missing value)'}")
        elif args[index + 1].startswith("--"):
            problems.append(f"{token} has no value; next token is {args[index + 1]}")
    print(f"{path.name}: {len(args)} tokens, problems={len(problems)}, booleans dangling={len(dangling)}")
    for item in problems + dangling:
        print(f"  {item}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
