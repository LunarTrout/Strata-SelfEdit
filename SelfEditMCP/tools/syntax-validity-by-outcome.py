"""Report whether candidate answers still parse as Python, split by pass and fail.

Why this exists. Semantic damage matters only if the code remains syntactically usable.

Usage:  python tools/syntax-validity-by-outcome.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import ast
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extract_code(content: str) -> str:
    blocks = re.findall(r"```(?:python)?\s*(.*?)```", content, flags=re.S)
    return "\n".join(blocks) if blocks else content


def main() -> int:
    for trial_id in (sys.argv[1:] or []):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        counts: Counter[str] = Counter()
        for pair in json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []:
            graders = pair.get("candidate_graders") or []
            leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
            if not leg_path.is_file() or not graders:
                continue
            content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
            code = extract_code(content)
            try:
                ast.parse(code)
                status = "parses"
            except SyntaxError:
                status = "syntax_error"
            counts[(status, all(g.get("passed") for g in graders))] += 1
        print(f"{trial_id[:8]}: {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
