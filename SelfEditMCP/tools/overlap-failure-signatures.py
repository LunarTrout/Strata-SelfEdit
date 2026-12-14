"""Compare failure signatures across two batches to measure how consistently the same defect repeats.

Usage:  python tools/overlap-failure-signatures.py TRIAL_A=LABEL TRIAL_B=LABEL
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def signatures(trial_id: str) -> set[str]:
    path = ROOT / "trials" / trial_id / "pairs.partial.json"
    if not path.is_file():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    out = set()
    for pair in data.get("pairs") or []:
        for grader in pair.get("candidate_graders") or []:
            if grader.get("passed"):
                continue
            text = str(grader.get("detail") or "")
            # Strip per-run temporary paths so identical defects normalise to one signature.
            text = re.sub(r"selfedit-case-\w+", "case", text)
            text = re.sub(r"[A-Za-z]:\\\\[^\n]*?test_answer\.py", "test_answer.py", text)
            text = re.sub(r"\s+", " ", text).strip()
            match = re.search(r"AssertionError: (\w+) .*got (.*?), want (.*)$", text)
            if match:
                out.add("|".join(match.groups()))
            else:
                out.add(text[:80])
    return out


def main() -> int:
    specs = sys.argv[1:3]
    ids = [spec.partition("=")[0] for spec in specs]
    labels = [spec.partition("=")[2] or ids[i][:8] for i, spec in enumerate(specs)]
    a, b = signatures(ids[0]), signatures(ids[1])
    print(f"{labels[0]}: {len(a)} distinct signatures")
    print(f"{labels[1]}: {len(b)} distinct signatures")
    shared = a & b
    print(f"shared: {len(shared)} -> {sorted(shared)[:4]}")
    if a and b:
        print(f"jaccard overlap: {len(shared) / len(a | b):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
