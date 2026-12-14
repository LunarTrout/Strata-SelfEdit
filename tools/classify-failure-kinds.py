"""Classify each failing candidate leg into a failure kind so doses can be compared by mechanism.

Usage:  python tools/classify-failure-kinds.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def classify(text: str) -> str:
    if "UnboundLocalError" in text or "NameError" in text or "TypeError" in text:
        return "code_error"
    if "IndexError" in text:
        return "index_error"
    if "SyntaxError" in text:
        return "syntax_error"
    match = re.search(r"AssertionError: (\w+)", text)
    if match:
        return f"assert_{match.group(1)}"
    if "no answer line" in text or not text.strip():
        return "empty_or_truncated"
    return "other_assert"


def main() -> int:
    specs = sys.argv[1:] or ["09debfb5a12ce7979344badd=plus20", "e4249806ecd6a395fc55b11a=minus8"]
    for spec in specs:
        trial_id, _, label = spec.partition("=")
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            print(f"{label or trial_id[:8]}: no pairs file")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        kinds: Counter[str] = Counter()
        failures = 0
        for entry in data.get("pairs") or []:
            for leg_name in ("base_graders", "candidate_graders"):
                for grader in entry.get(leg_name) or []:
                    if not grader.get("passed"):
                        failures += 1
                        kinds[classify(str(grader.get("detail") or ""))] += 1
        print(f"{label or trial_id[:8]}: {failures} failing legs -> {dict(kinds)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
