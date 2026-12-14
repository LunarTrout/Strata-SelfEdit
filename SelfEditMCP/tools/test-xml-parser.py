"""Check that workspace_driver parses the tool-call format Qwen4 actually emits.

Baseline 7365e8b43e59fc66755b1eff lost seven of thirteen steps in tb-organization-json to
'unparsed reply' because _first_json looks for a brace and the model replies with an XML
call.  This is the smallest test that would have caught it.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workspace_driver import _first_json, _first_xml  # noqa: E402

CASES = [
    ("xml list_dir",
     "<function=list_dir>\n<parameter=path>\n.\n</parameter>\n</function>",
     {"tool": "list_dir", "args": {"path": "."}}),
    ("xml write_file drops surrounding newlines but keeps indentation",
     "<function=write_file>\n<parameter=path>\nmove.py\n</parameter>\n"
     "<parameter=content>\ndef move(board, direction):\n    return board, 0\n</parameter>\n</function>",
     {"tool": "write_file",
      "args": {"path": "move.py", "content": "def move(board, direction):\n    return board, 0"}}),
    ("xml write_file keeps a leading indent on the first line",
     "<function=write_file>\n<parameter=path>\nm.py\n</parameter>\n"
     "<parameter=content>\n    pass\n</parameter>\n</function>",
     {"tool": "write_file", "args": {"path": "m.py", "content": "    pass"}}),
    ("xml final",
     "<function=final>\n<parameter=value>\ndone\n</parameter>\n</function>",
     {"final": "done"}),
    ("json still wins",
     '{"tool": "read_file", "args": {"path": "x.py"}}',
     {"tool": "read_file", "args": {"path": "x.py"}}),
    ("xml on prose returns None",
     "I will now look at the schema.",
     None),
]

failures = 0
for name, text, want in CASES:
    got_json = _first_json(text)
    got = got_json if got_json is not None else _first_xml(text)
    ok = got == want
    failures += 0 if ok else 1
    print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    if not ok:
        print(f"        want {want!r}")
        print(f"        got  {got!r}  (json path alone: {got_json!r})")

# The regression that motivated this: an XML call must not fall through to 'unparsed'.
xml = "<function=list_dir>\n<parameter=path>\n.\n</parameter>\n</function>"
if _first_json(xml) is not None:
    print("  FAIL json parser should not match an XML call")
    failures += 1
if _first_xml(xml) is None:
    print("  FAIL xml parser returned None on an XML call")
    failures += 1

print("FAILURES:", failures)
sys.exit(1 if failures else 0)