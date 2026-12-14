"""Classify ordering failures by how many expected names survive in the final answer line.

Why this exists. The retracted claims came from free-text positions; reading the answer line gives the real defect.

Usage:  python tools/classify-answer-completeness.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ascii_safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def last_answer(content: str) -> str:
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    for line in reversed(lines):
        if "[" in line and "]" in line:
            return line
    return lines[-1] if lines else ""


def main() -> int:
    kinds: Counter[str] = Counter()
    examples: list[str] = []
    for trial_id in (sys.argv[1:] or ["0493938651fef7b10fc74a35"]):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        for pair in json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []:
            graders = pair.get("candidate_graders") or []
            detail = next((str(g.get("detail") or "") for g in graders if not g.get("passed")), "")
            match = re.search(r"must contain '(\[[^']*\])'", detail)
            if not match:
                continue
            expected = [w.strip().lower() for w in match.group(1).strip("[]").split(",")]
            leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
            content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
            answer = last_answer(content).lower()
            present = sum(1 for name in expected if name in answer)
            kinds[f"{present}_of_{len(expected)}"] += 1
            if len(examples) < 3:
                examples.append(ascii_safe(last_answer(content))[:60])
    print(f"surviving names per failing answer: {dict(kinds)}")
    for example in examples:
        print(f"   e.g. {example!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
