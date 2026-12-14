"""Emit a single-case manifest replicating the session's first verified repair.

Why this case and not another. Trial 49d4c68207960cf30a2a0a1a ran rank-1 (1121f762, blk.23, alpha -8)
as candidate against bare on bench/fail3.json and produced 1 win / 0 losses / 1 tie / 1 both_failed.
The win was checked by CONTENT: the oracle sorts j, p, a, b, c, d, e, f...; the base leg emits
`allot, EMBARK, chauncey`, placing embark (e) before the whole c-block, while the candidate emits
`disenfranchisement, EMBARK, fatten` -- exactly the oracle order, at temperature 0 with a clean stop.

Why it must be replicated. n=1 has flipped a sign three times this session: b753ceb7's state-step-59
win vanished under a fresh denominator, and web_of_lies-1 gave a win against one harness, a tie
against another and a loss against a third. A single verified repair is still one sample.

The manifest shape below was paid for, not guessed. The first version emitted a flat `cases` list with
`input.task` and `graders: [{kind, expected}]`, and submit_trial rejected it outright: "groups must be
a non-empty list". The working shape is taken verbatim from fail3-hard-paired.json, whose word_sorting-1
case this replication mirrors:

    groups[0].defaults = {driver: {id: "prompt", version: "1"}, graders: [{id: "contains"}]}
    case = {id, held_out, fresh_replay, input: {prompt}, oracle: {answer}, max_tokens}

Three things that differ from the obvious and are each load-bearing:

* The prompt lives under `input.prompt` for a prompt-driver case, not `input.task` (that key belongs to
  workspace cases such as lean4-proof).
* The expected string lives under `oracle.answer`, not under a per-case grader list.
* `fresh_replay: true` sits on the CASE, not inside `input`. trials_runner.py reads
  case.get("fresh_replay") at case level, so putting it in input silently returned cached legs -- which
  is what made the b753ceb7 win unreproducible.

Prompt, answer and budget are COPIED from bench/fail3.json rather than retyped, so provenance holds and
an upstream change propagates. word_sorting-1 runs at 4096 here while the same id carries 700 in
bbeh-hard and 8192 in bbeh23: one id, three budgets.

Usage:  python tools/make-word-sorting-replication.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "bench" / "fail3.json"
OUT = ROOT / "trials" / "manifests" / "word-sorting-1-replication.json"

CASE_ID = "word_sorting-1"
FAMILY = "word_sorting_replication"

# Only used if fail3.json omits the field; explicit rather than defaulting silently.
SOURCE_MAX_TOKENS_FALLBACK = 4096


def source_cases() -> list[dict]:
    """Read the case list out of fail3.json, which stores prompts as bare strings under `input`."""
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    cases = data.get("cases") if isinstance(data, dict) else data
    if not isinstance(cases, list):
        raise SystemExit(f"{SOURCE} has neither a top-level list nor a 'cases' key")
    return cases


def main() -> None:
    match = [c for c in source_cases() if c.get("id") == CASE_ID]
    if not match:
        available = ", ".join(str(c.get("id")) for c in source_cases())
        raise SystemExit(f"{CASE_ID} not found in {SOURCE.name}; present: {available}")
    case = match[0]

    prompt = case["input"]
    if isinstance(prompt, dict):
        prompt = prompt.get("prompt") or prompt.get("task", "")

    entry = {
        "id": CASE_ID,
        # Held out: the edit was fitted on other cases, so a win here carries more than one there.
        "held_out": True,
        # Case LEVEL, deliberately -- see the module docstring.
        "fresh_replay": True,
        "input": {"prompt": prompt},
        "oracle": {"answer": case.get("target")},
        # Copied from the source, not chosen here.
        "max_tokens": case.get("max_tokens") or SOURCE_MAX_TOKENS_FALLBACK,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "name": f"{CASE_ID}-replication",
        # diagnostic, not capability: one win is one sample, and the capability criterion needs 2.
        "promotion": "diagnostic",
        "note": ("Replicates trial 49d4c68207960cf30a2a0a1a's verified repair of word_sorting-1 under "
                 "rank-1 1121f762 against bare. Prompt, answer and budget copied from bench/fail3.json; "
                 "manifest shape mirrored from trials/manifests/fail3-hard-paired.json."),
        "source": str(SOURCE.relative_to(ROOT)),
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 240000},
        "groups": [{
            "id": FAMILY,
            "defaults": {
                "driver": {"id": "prompt", "version": "1"},
                "graders": [{"id": "contains"}],
            },
            "cases": [entry],
        }],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {OUT}")
    print(f"  group={FAMILY} case={CASE_ID} held_out=True fresh_replay=True")
    print(f"  prompt={len(prompt)} chars  answer={str(entry['oracle']['answer'])[:60]}...")
    print(f"  max_tokens={entry['max_tokens']}")


if __name__ == "__main__":
    main()
