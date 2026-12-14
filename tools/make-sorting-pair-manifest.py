"""Emit a two-case package: the failing sorting case as target, the passing one as guard.

Why this shape. The engine is not deterministic at temperature 0 -- seven identical prefills spanned margin
0.4546 to 0.7646 (sd about 0.111) -- so single-episode verdicts flip on their own. A dose ladder measured one
case at a time would then be a lottery. This package puts BOTH cases in one trial: word_sorting-1 from
bench/fail3.json is the live failure (it failed bare in bcda2bdf and passed base in bbe7a344), and
word_sorting-0 from bench/bbeh23.json passes bare, so a candidate that repairs one while breaking the other
is visible within a single run instead of across two noisy ones.

Both prompts and targets are copied verbatim from the bench files; nothing is reworded and no oracle is
invented. Two cases also keeps the packet inside the one-to-three range that survives lease flakiness.

Usage:  python tools/make-sorting-pair-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "trials" / "manifests" / "sorting-target-guard.json"
TARGET = ROOT / "trials" / "manifests" / "fail3-hard-paired.json"   # word_sorting-1 lives here
GUARD = ROOT / "bench" / "bbeh23.json"                               # word_sorting-0 lives here
MAX_TOKENS = 4096


def find(path: Path, case_id: str) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        entries.extend(group.get("cases") or [])
    for entry in entries:
        if isinstance(entry, dict) and entry.get("id") == case_id:
            return entry
    raise SystemExit(f"{case_id} not found in {path}")


def as_case(bench_case: dict, fresh: bool) -> dict:
    """Mirror the accepted single-case form: input.prompt, oracle.answer, per-case max_tokens."""
    prompt = bench_case.get("input")
    if isinstance(prompt, dict):
        prompt = prompt.get("prompt")
    answer = bench_case.get("target") or (bench_case.get("oracle") or {}).get("answer")
    case = {"id": bench_case.get("id") or "unknown", "held_out": True,
            "input": {"prompt": prompt}, "oracle": {"answer": answer},
            "max_tokens": int(bench_case.get("max_tokens") or MAX_TOKENS)}
    # STRATA_FORCE_FRESH marks the CASE level, where trials_runner reads it. Trial 03f5623f scored a win
    # using base_reused 2 and proof_source null -- both base legs came from cache, and cached base verdicts
    # flip between runs on this checkpoint (word_sorting-1 failed, failed, then passed). A fresh confirmation
    # therefore has to regenerate them rather than inherit them.
    if fresh:
        case["input"]["fresh_replay"] = True
    return case


def main() -> None:
    target_entry = find(TARGET, "word_sorting-1")
    guard_entry = find(GUARD, "word_sorting-0")
    import os
    fresh = bool(os.environ.get("STRATA_FORCE_FRESH"))
    cases = [as_case(target_entry, fresh), as_case(guard_entry, fresh)]

    OUT.write_text(json.dumps({
        "name": "sorting-target-guard",
        "promotion": "diagnostic",
        "note": ("Dose-ladder package: word_sorting-1 as target (fails bare), word_sorting-0 as guard "
                 "(passes bare). Both prompts and answers copied verbatim."),
        "source": "bench/fail3-hard-paired.json + bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 30000},
        "groups": [{"id": "sorting_pair",
                    "defaults": {"driver": {"id": "prompt", "version": "1"},
                                 "graders": [{"id": "contains"}]},
                    "cases": cases}],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {OUT}")
    for entry in cases:
        answer = (entry.get("oracle") or {}).get("answer")
        print(f"  {entry['id']:<18} prompt={len(str(entry['input']['prompt'])):>5} chars  "
              f"max_tokens={entry['max_tokens']}  answer={str(answer)[:30]!r}")


if __name__ == "__main__":
    main()
