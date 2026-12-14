"""Control for the no-op write hint: identical content is reported, changed content is not.

Usage:  python tools/test-noop-write-hint.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workspace_driver import _action  # noqa: E402


def main() -> int:
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        written = {}
        act = {"tool": "write_file", "args": {"path": "check.py", "content": "x = 1"}}
        first = _action(root, act, written=written)
        again = _action(root, dict(act), written=written)
        changed = _action(root, {"tool": "write_file", "args": {"path": "check.py", "content": "x = 2"}},
                          written=written)
        state = (root / "check.py").read_text(encoding="utf-8")
        cases = [
            ("first write reports success", first.startswith("wrote"), first),
            ("identical rewrite reported as unchanged", again.startswith("unchanged"), again),
            ("changed write reports success", changed.startswith("wrote"), changed),
            ("file holds the newest content", state == "x = 2", state),
            ("no written-dict still writes normally", _action(root, {"tool": "write_file",
             "args": {"path": "other.py", "content": "y"}}, None).startswith("wrote"), ""),
        ]
        for name, ok, detail in cases:
            failures += 0 if ok else 1
            print(f"  {'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  got={detail!r}"))
    print(f"\nFAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
