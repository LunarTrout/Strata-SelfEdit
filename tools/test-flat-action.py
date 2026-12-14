"""Check that workspace_driver._action accepts the flat argument shape as well as the nested one.

Trial 8fbc0fb50c8f30c7f5423445 spent ten consecutive turns on one error -- 'write_file needs
args.content as a string' -- because the model emitted {"tool": "write_file", "path": ...,
"content": ...} with no args wrapper, while _action read action.get("args").  Half the episode
was that single repeated line.

_action now falls back to the top-level keys minus "tool" when args is not a dict, which parses
what the model actually writes instead of arguing with it -- the same treatment _first_xml gives
the XML form and the same reasoning as tools/test-xml-parser.py covers for that parser.

    python tools/test-flat-action.py
"""

from __future__ import annotations

import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import workspace_driver as wd  # noqa: E402


def main() -> int:
    failures = 0
    root = pathlib.Path(tempfile.mkdtemp())

    def run(label, action, expect):
        nonlocal failures
        try:
            out = wd._action(root, action)
        except Exception as exc:                       # a raise here kills the whole episode
            out = f"RAISED {type(exc).__name__}: {exc}"
        ok = expect(out or "")
        if not ok:
            failures += 1
        print(("  ok   " if ok else "  FAIL ") + label)
        if not ok:
            print(f"         got: {(out or '')[:160]!r}")

    # The flat shape must now work exactly like the nested one.
    run("flat write_file writes the file",
        {"tool": "write_file", "path": "move.py", "content": "def move():\n    pass\n"},
        lambda o: "error" not in (o or "").lower())
    run("nested write_file still works",
        {"tool": "write_file", "args": {"path": "move2.py", "content": "x = 1\n"}},
        lambda o: "error" not in (o or "").lower())
    run("written flat content is readable back verbatim",
        {"tool": "write_file", "path": "read-me.txt", "content": "line one\nline two\n"},
        lambda o: (root / "read-me.txt").is_file() and
                  (root / "read-me.txt").read_text(encoding="utf-8") == "line one\nline two\n")

    # list_dir with a flat path must behave like the nested one.
    (root / "sub").mkdir()
    run("flat list_dir lists the workspace",
        {"tool": "list_dir", "path": "."},
        lambda o: "read-me.txt" in o)
    run("list_dir with no args defaults to '.'",
        {"tool": "list_dir"},
        lambda o: "error" not in (o or "").lower())

    # A path escaping the workspace stays an observation, not a crash -- the fix that trial
    # 90dcb02990abdee778fdc35c and baseline 689c5f9eb74b59aa54307c01 needed.
    run("escaping path returns an error string, not a raise",
        {"tool": "read_file", "path": "../../etc/passwd"},
        lambda o: (o or "").startswith("error:"))

    print(f"\nFAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())