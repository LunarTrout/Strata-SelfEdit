"""Emit a 2048 workspace manifest that forces a FRESH base and raises the ceiling.

Two problems with the pair taken so far, both fixed here.

First, the base.  baseline_trial e6e94073c47f0247e25e7008 came back base_reused 1 at
elapsed_s 0.094: the case_key covers driver, input, max_tokens, effort, budget, model, server,
sampling, identity and adapter, and none of those changed, so the engine handed back the base
leg stored by eb94885e -- which ran under the OLD parser.  The pair was therefore an old-parser
base against a new-parser candidate.  fresh_replay: true is the field trials_runner.py already
honours (L941: `base = None if case.get("fresh_replay") else cache_get(...)`), so setting it
forces the base to be generated again under the current driver.

Second, the ceiling.  The candidate hit 'output limit exhausted' at step 14 with completion
exactly 24000, the case's max_tokens.  EVALUATION.md is explicit that "заданный лимит сам по
себе ничего не говорит о достаточности бюджета", so the only way to know whether the wall was
binding is to raise it and see.  40000 gives the episode two thirds more room.

The behavioural finding this is aimed at: the candidate wrote move.py on step 1, then rewrote
check.py -- the TEST -- five times (steps 4, 5, 7, 10, 12) against AssertionErrors on 'right',
'up' and 'left', instead of fixing the implementation.  That is a concrete, quotable failure
mode and a better target than a missing diacritic.

Usage:  python tools/make-2048-fresh-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "manifests" / "2048-move-workspace-replica.json"
OUT = ROOT / "trials" / "manifests" / "2048-move-workspace-fresh.json"

FRESH_MAX_TOKENS = 40000

# Two legs have to fit inside one budget.  Trial 60993a4b5b4d5f5bb9c2d5ca ran the base leg alone
# for 114700 tokens against a 100000 ceiling, so it stopped at status partial with pairs: 0 and
# families: {} -- the candidate never ran and the total-tokens counter added this session was
# never exercised.  A single leg's cost is dominated by prompt tokens (the base leg of trial
# c122e7a5baca7ec77acffcdf spent 49512 prompt against 12546 completion), and prompt grows with
# every accumulated turn, so budgeting for one leg is not enough.  300000 leaves room for two
# legs of roughly 115000 each plus headroom.
# Raised again after trial 57ecb523aecc15eaff2a5b5f: that pair spent 268575 tokens of the
# 300000 ceiling (base leg alone was 158496, candidate 110079), so a longer pair could starve the
# candidate leg exactly the way 60993a4b5b4d5f5bb9c2d5ca starved it at 100000. 420000 leaves room
# for two legs of roughly 160000 each plus headroom.
FRESH_MAX_TOTAL_TOKENS = 420000


def main() -> None:
    manifest = json.loads(SOURCE.read_text(encoding="utf-8"))
    manifest["name"] = "2048-move-workspace-fresh"
    manifest["note"] = (
        "2048 workspace episode with fresh_replay: true and a raised ceiling, so the pair is "
        "honest on both axes.  The base leg is forced to regenerate under the CURRENT driver "
        "instead of being handed back from eb94885e's old-parser cache, and max_tokens goes from "
        "24000 to 40000 because the candidate hit 'output limit exhausted' at exactly 24000 and "
        "EVALUATION.md says a given limit alone says nothing about budget sufficiency.\n"
        "\n"
        "Aimed at a behavioural failure mode, not an interface one: the candidate wrote move.py "
        "on step 1, then rewrote check.py -- the test -- five times against AssertionErrors on "
        "'right', 'up' and 'left' instead of fixing the implementation."
    )
    manifest["source"] = "trials/manifests/2048-move-workspace-replica.json"

    manifest["budget"] = {"max_total_tokens": FRESH_MAX_TOTAL_TOKENS}

    for group in manifest.get("groups", []):
        for case in group.get("cases", []):
            case["fresh_replay"] = True
            case["max_tokens"] = FRESH_MAX_TOKENS
            case["input"] = dict(case.get("input") or {})
            # A distinct replica value keeps this manifest's case_key clear of the replica
            # manifest's, so its base cannot be served from that cache either.
            case["input"]["replica"] = 3

    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for group in manifest.get("groups", []):
        for case in group.get("cases", []):
            print(f"  {case['id']:<26} max_tokens={case['max_tokens']:<6} "
                  f"max_total_tokens={(manifest.get('budget') or {}).get('max_total_tokens')} "
                  f"fresh_replay={case['fresh_replay']} replica={case['input'].get('replica')} "
                  f"max_steps={case['input'].get('max_steps')}")


if __name__ == "__main__":
    main()