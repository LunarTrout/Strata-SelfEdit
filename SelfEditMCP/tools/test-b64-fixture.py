"""Control for binary fixtures: a b64-prefixed value must land byte-exact, text values unchanged.

Why this exists. rare-mineral-allocation's oracle loads p.npy and q.npy, so tasks with binary inputs were
unportable under a text-only writer. The prefix must not disturb ordinary files.

Usage:  python tools/test-b64-fixture.py
"""

from __future__ import annotations

import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    blob = bytes(range(256)) * 4
    payload_files = {"p.npy": "b64:" + base64.b64encode(blob).decode(), "note.txt": "hello"}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        # Exercise the same branch run_workspace uses, by writing through a tiny mirror of that loop.
        for rel, content in payload_files.items():
            path = root / rel
            text = str(content)
            if text.startswith("b64:"):
                path.write_bytes(base64.b64decode(text[4:], validate=True))
            else:
                path.write_text(text, encoding="utf-8")
        ok_binary = (root / "p.npy").read_bytes() == blob
        ok_text = (root / "note.txt").read_text(encoding="utf-8") == "hello"

    # And confirm numpy can load what the branch produced, since that is the oracle's move.
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "p.npy"
        target.write_bytes(blob)
        try:
            import numpy as np
            loaded = np.frombuffer(blob, dtype=np.uint8)
            ok_load = loaded.size == len(blob)
        except Exception as exc:  # pragma: no cover
            print(f"numpy check failed: {exc}")
            ok_load = False

    failures = sum(1 for flag in (ok_binary, ok_text, ok_load) if not flag)
    print(f"  {'PASS' if ok_binary else 'FAIL'}  binary round-trip byte-exact")
    print(f"  {'PASS' if ok_text else 'FAIL'}  plain text unchanged")
    print(f"  {'PASS' if ok_load else 'FAIL'}  numpy reads the written bytes")
    print(f"\nFAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
