"""Control for the rule that an executable action beats a premature final declaration.

Why this control exists. Trial 99fed2cd terminated at step 1 because its first response held {"final": ...} and
then {"tool": "list_dir", ...}; the driver read the head object only. The fix prefers a tool when both appear,
so the cases worth checking are: both present (tool wins), final alone (final kept), tool alone (tool kept),
and prose with no JSON at all (nothing parsed).

Usage:  python tools/test-tool-over-final.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workspace_driver import _first_json, _json_objects  # noqa: E402


def choose(content: str):
    """Mirror run_episode's selection rule so the control tests the same logic."""
    action = _first_json(content)
    if isinstance(action, dict) and "final" in action:
        for other in _json_objects(content):
            if isinstance(other, dict) and "tool" in other:
                return other
    return action


CASES = [
    ('both', '{"final": "I will inspect"}\n\n{"tool": "list_dir", "args": {"path": "."}}', "tool"),
    ('final only', '{"final": "done"}', "final"),
    ('tool only', '{"tool": "read_file", "args": {"path": "a.txt"}}', "tool"),
    ('prose only', 'Sure, let me look at the files first.', "none"),
    # The exact response that ended trial 99fed2cd after one step.
    ('observed reply', '{"final": "I\'ll start by inspecting the sandbox to see forward.py and any existing files."}\n\n{"tool": "list_dir", "args": {"path": "."}}', "tool"),
    ('fenced pair', '```json\n{"final": "x"}\n```\n{"tool": "write_file", "args": {"path": "out.txt"}}', "tool"),
]


def main() -> int:
    failures = 0
    for name, content, expected in CASES:
        action = choose(content)
        if expected == "tool":
            got = "tool" if isinstance(action, dict) and "tool" in action else "final/none"
        elif expected == "final":
            got = "final" if isinstance(action, dict) and "final" in action else "other"
        else:
            got = "none" if action is None else "parsed"
        ok = got == expected
        failures += 0 if ok else 1
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<12} expected={str(expected):<8} got={got}")
    print(f"\nFAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
