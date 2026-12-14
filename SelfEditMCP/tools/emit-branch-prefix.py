"""Emit the token ids of one branch's conversation up to its last message, for capture at a real state.

Why this exists. The contrast fit needs states captured along the failing and passing branches themselves; these files
exist as events streams, so the prefix is rebuilt from them instead of approximated by a prompt-only scan.

Usage:  python tools/emit-branch-prefix.py LEG.json --out PREFIX.tokens [--tail-chars 400]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def message_texts(event: dict) -> list[str]:
    """Collect text of completed messages; the stream stores them under a message object."""
    if event.get("type") != "message_end":
        return []
    message = event.get("message") or {}
    body = message.get("content")
    if isinstance(body, str):
        return [body] if body.strip() else []
    out: list[str] = []
    for block in body or []:
        if isinstance(block, dict):
            for key in ("text", "thinking"):
                value = block.get(key)
                if isinstance(value, str) and value.strip():
                    out.append(value)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("leg")
    parser.add_argument("--out", required=True)
    parser.add_argument("--tail-chars", type=int, default=400)
    options = parser.parse_args()

    leg = json.loads((ROOT / options.leg).read_text(encoding="utf-8"))
    stream = Path(leg["pi_events"])
    text_parts: list[str] = []
    with stream.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            text_parts.extend(message_texts(event))
    prefix = "\n".join(part for part in text_parts if part.strip())
    Path(options.out).with_suffix(".txt").write_text(prefix, encoding="utf-8")
    print(f"messages {len(text_parts)} chars {len(prefix)} wrote {options.out}.txt")
    print(f"tail: {prefix[-options.tail_chars:].encode('ascii', 'replace').decode()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
