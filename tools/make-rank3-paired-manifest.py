"""Emit the paired manifest that confirms or kills the session's first two-win screen.

quick_eval on bbeh-hard returned wins 2 / losses 0 / ties 0 / both_failed 4 for c89b2192aec3427826e683e5
(a rank-3 edit on blk.23.attn_output.weight).  The two wins are word_sorting-0 and web_of_lies-0, and
on BOTH the candidate used fewer tokens than base (504 against 700, 481 against 500), so this is not
a win bought with more computation.  Against the rank-1 leader on the same suite -- which returned
1 win / 5 both_failed -- web_of_lies-0 moved from both_failed to win.

Three reasons this needs the paired runner rather than a celebration:

  * The two instruments measure different things.  quick_eval compares against BARE; the paired
    runner compares the candidate against its PARENT.  This session already recorded six cases
    where they diverged, and no screen verdict has yet survived unconfirmed.
  * It is n=1 per case.  Five repeats of the agent episode straddled zero with a median of -574,
    and one repeat outright reversed the sign of a token reading.
  * Four of six cases were budget-bound -- word_sorting-1 at 900/900, both time_arithmetic cases
    at 1000/1000, web_of_lies-1 at 1200/1200 -- every one exactly at its declared ceiling.

web_of_lies-1 is included as the budget control WITH ITS CEILING RAISED, because EVALUATION.md is
explicit that a given limit says nothing about sufficiency on its own.  If it passes when raised,
the wall was binding and the screen understated the edit.

Prompts and oracles are copied from bench/bbeh-hard.json rather than retyped, so provenance holds
and an upstream change propagates.

Usage:  python tools/make-rank3-paired-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh-hard.json"
OUT = ROOT / "trials" / "manifests" / "rank3-paired-confirmation.json"

# case_id, held_out, why, ceiling override (None keeps the official budget)
CASES = [
    ("word_sorting-0", True,
     "quick_eval win: base failed with an empty tail at 700, candidate passed 'Final answer: 2' at 504",
     None),
    ("web_of_lies-0", True,
     "quick_eval win AND the one case rank-3 flipped relative to the rank-1 leader's screen",
     None),
    ("web_of_lies-1", False,
     "budget control: both_failed at 1200/1200 in the screen; ceiling raised to test sufficiency",
     8192),
]


def main() -> None:
    data = json.loads(BENCH.read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in data["cases"]}

    cases = []
    for case_id, held_out, why, ceiling in CASES:
        case = by_id.get(case_id)
        if case is None:
            raise SystemExit(f"{case_id} is not in {BENCH.name}")
        official = case.get("max_tokens") or 4096
        entry = {
            "id": case_id,
            "why": why,
            # fresh_replay so a REPEAT cannot be served from cache.  Trial f62cfec412c6ec5cd0c4f057
            # was the first run of this manifest, so all three base legs came back cached false by
            # accident of new keys; the next submission would otherwise hand back those same legs
            # and measure the candidate against a frozen denominator -- exactly the defect that made
            # b753ceb7's win unreproducible in 49bf46fc8ef17fff544d9970.
            "fresh_replay": True,
            # held_out marks the cases the edit was not tuned on, so a win there carries weight.
            "held_out": held_out,
            "input": {"prompt": case["input"]},
            "oracle": {"answer": case["target"]},
            "max_tokens": ceiling or official,
        }
        if ceiling:
            entry["ceiling_raised_from"] = official
        cases.append(entry)

    manifest = {
        "name": "rank3-paired-confirmation",
        # diagnostic, not capability: the capability criterion needs 2 wins and has blocked single
        # and paired packages twice with "criterion unreachable: 0 win(s), 1 case(s) left, need 2".
        "promotion": "diagnostic",
        "note": (
            "Paired confirmation of c89b2192aec3427826e683e5 -- rank 3 on blk.23.attn_output.weight, "
            "packed from a THREE-row fit after build_projection_program showed that requesting rank 3 "
            "with one row silently returns rank 1.  Its bbeh-hard screen returned wins 2 / losses 0 "
            "against bare, and both wins cost the candidate FEWER tokens than base.\n"
            "\n"
            "This package asks the three questions the screen cannot: does it survive the paired "
            "runner (which compares against the parent, not bare), does either win repeat, and was "
            "the wall binding web_of_lies-1?\n"
            "\n"
            "Note what is being confirmed: rank 3 at DEFAULT protection, i.e. the variant whose "
            "protected_shift_rms was 36x larger than rank 1's.  If this confirms, the disturbance "
            "carries signal and the protection trade-off was measuring the wrong axis."
        ),
        "source": "bench/bbeh-hard.json (BIG-Bench Extra Hard subset, arXiv 2502.19187v2)",
        "reasoning_effort": "max",
        # Three two-leg packets with one raised ceiling; sized for both legs as 60993a4b showed
        # an undersized budget drops cases silently instead of reporting an error.
        "budget": {"max_total_tokens": 200000},
        "groups": [{
            "id": "rank3_confirm",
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
        raised = case.get("ceiling_raised_from")
        budget = f"{case['max_tokens']}" + (f" (raised from {raised})" if raised else "")
        print(f"  {case['id']:<20} held_out={str(case['held_out']):<5} max_tokens={budget:<18} "
              f"oracle={ascii(case['oracle']['answer'])}")


if __name__ == "__main__":
    main()