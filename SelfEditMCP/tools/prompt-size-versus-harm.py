"""Relate prompt size of measured cases to their loss rate at the damaging dose.

Usage:  python tools/prompt-size-versus-harm.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent

# Case ids measured today at alpha plus twenty, with paired losses recorded in this session.
MEASURED = {
    "regression-2048-move": 24 / 48,
    "time_arithmetic-0": 6 / 18,
    "hyperbaton-0": 0 / 19,
    "word_sorting-0": 3 / 16,
}


def prompt_chars(case_id: str) -> int | None:
    for name in ("bench/bbeh-hard.json", "bench/bbeh23.json", "trials/regressions/core.json"):
        path = ROOT / name
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        cases = data.get("cases") if isinstance(data, dict) else data
        for case in cases or []:
            if case.get("id") == case_id:
                entry = case.get("input")
                text = entry.get("prompt", "") if isinstance(entry, dict) else str(entry or "")
                if not text and isinstance(case.get("task"), dict):
                    text = str(case["task"].get("goal", ""))
                return len(text)
    return None


def main() -> int:
    rows = [(cid, prompt_chars(cid), rate) for cid, rate in MEASURED.items()]
    sizes = [r[1] for r in rows if r[1]]
    rates = [r[2] for r in rows if r[1]]
    for cid, size, rate in rows:
        print(f"{cid:<26} prompt {size} chars | loss rate {rate:.2f}")
    if len(sizes) > 3:
        rho, p = stats.spearmanr(sizes, rates)
        print(f"\nspearman rho={rho:.2f} p={p:.2f} over {len(sizes)} cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
