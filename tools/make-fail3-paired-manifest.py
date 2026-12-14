"""Emit the paired manifest for bench/fail3.json -- this session's designated hard set.

Why the case selection was wrong before.  AGENTS.md says to take cases from bench/ that are ones
the model DOES badly ("те, в которых qwen4-35b сосёт"), and fail3.json is exactly that: three
cases at the boundary of difficulty -- word_sorting-1, web_of_lies-1, boolean_expressions-0.
The rank-3 confirmation instead used word_sorting-0 and web_of_lies-0, neither of which is in
that set, and both of which behaved like coin flips: web_of_lies-0 came out tie then loss across
two repeats and web_of_lies-1 win then tie.  A case the baseline passes about half the time cannot
separate an edit from noise, because the verdict it would have to beat is already random.

So this manifest runs the hard set, and it does it two ways:
  * as a BASELINE trial (no adapter) to measure what bare actually scores there -- if bare passes
    most of fail3 too, then nothing in bench/ is hard enough for this instrument;
  * as candidate trials against the parent, which is EVALUATION.md's comparison rule.

Prompts, oracles and per-case budgets are copied from bench/fail3.json rather than retyped, so
provenance holds and an upstream change propagates.  fresh_replay is set on every case because a
repeat must not be served from cache -- that is the defect that made b753ceb7's win unreproducible.

Usage:  python tools/make-fail3-paired-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "fail3.json"
OUT = ROOT / "trials" / "manifests" / "fail3-hard-paired.json"


def main() -> None:
    data = json.loads(BENCH.read_text(encoding="utf-8"))
    raw_cases = data.get("cases")
    if raw_cases is None:
        for group in data.get("groups", []):
            raw_cases = raw_cases or []
            raw_cases.extend(group.get("cases", []))
    if not raw_cases:
        raise SystemExit(f"{BENCH.name} yielded no cases")

    cases = []
    for case in raw_cases:
        # fail3.json stores the prompt as a bare STRING under input, unlike bbeh23.json and
        # bbeh-hard.json where input is an object with a prompt key.  Reading it one way only gave
        # AttributeError: 'str' object has no attribute 'get'.
        prompt = case.get("input")
        if isinstance(prompt, dict):
            prompt = prompt.get("prompt")
        if not isinstance(prompt, str) or not prompt:
            raise SystemExit(f"{case['id']} has no usable prompt")
        entry = {
            "id": case["id"],
            # Every hard case is held_out: the edit was not tuned on them, so a win there carries
            # weight that a win on a case seen before would not.
            "held_out": True,
            "input": {"prompt": prompt},
            "oracle": {"answer": case.get("target")},
            # The official per-case ceiling, copied rather than overridden.  bbeh-hard cases run
            # 500-1600 tokens; raising them here would answer a different question than hardness.
            "max_tokens": case.get("max_tokens") or 4096,
            "fresh_replay": True,
        }
        cases.append(entry)

    for case in cases:
        print(f"  reading {case['id']:<24} prompt={len(case['input']['prompt'])} chars, "
              f"budget={case['max_tokens']}")

    manifest = {
        "name": "fail3-hard-paired",
        # diagnostic, not capability: the capability criterion needs 2 wins and has blocked
        # packages twice with "criterion unreachable: 0 win(s), 1 case(s) left, need 2".
        "promotion": "diagnostic",
        "note": (
            "The hard set.  AGENTS.md designates bench/fail3.json as the cases qwen4-35b does badly, "
            "and the rank-3 confirmation had strayed to word_sorting-0 and web_of_lies-0 -- neither "
            "in this set -- where two repeats produced tie/loss and win/tie.  A case the baseline "
            "passes about half the time cannot separate an edit from noise.\n"
            "\n"
            "Run first as a baseline trial with no adapter, to measure what bare scores here.  If "
            "bare passes most of fail3, the instrument is too coarse for anything in bench/ and the "
            "next step is Terminal-Bench's hard tier (57 tasks), not another BBEH suite."
        ),
        "source": "bench/fail3.json (BIG-Bench Extra Hard subset, arXiv 2502.19187v2)",
        "max_tokens": 4096,
        "reasoning_effort": "max",
        # Sized for BOTH legs: 60993a4b showed an undersized ceiling drops cases silently,
        # reporting status partial instead of erroring.
        "budget": {"max_total_tokens": 200000},
        "groups": [{
            "id": "fail3_hard",
            "defaults": {
                "driver": {"id": "prompt", "version": "1"},
                "graders": [{"id": "contains"}],
            },
            "cases": cases,
        }],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for case in cases:
        print(f"  {case['id']:<24} held_out={str(case['held_out']):<5} "
              f"max_tokens={case['max_tokens']:<6} oracle={ascii(case['oracle']['answer'])}")


if __name__ == "__main__":
    main()