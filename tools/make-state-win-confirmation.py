"""Emit a fresh-denominator variant of the one manifest that produced this session's win.

Trial b753ceb7354ae48e0c24cec6 (adapter 2f1894ed3e6c6d1891f34e79, alpha -16, layer 23) returned
wins 1 / losses 0 with state-step-59 graded 'win' -- "candidate passed, base failed".  It is the
only paired-runner verdict in the session that calls an edit better than its parent, so it is the
one result worth re-measuring rather than repeating a case already shown to straddle zero five
times.

Two things kept it at half-confirmed, and this variant removes both:

  * summary.base_reused was 3.  Every base leg came from cache, so the denominator was frozen
    while the candidate was measured fresh.  None of the three state-transition manifests sets
    fresh_replay, which is why.  Setting it here forces both legs to be generated now.
  * It ran under serve_sha 5c4a0a7aab3d769f with context_native 262144.  The current build is
    092d68c32ff5f6e1 at 524288, and identity feeds case_key -- so a re-run lands in the same
    cache namespace only because fresh_replay bypasses the lookup entirely.

The budget is raised too.  state-transition-semantic-max.json declares max_total_tokens 14000
across three two-leg packets; trial 489c7dca6d1b1801a9d1c7c7 showed what an undersized ceiling
does to a four-case bundle -- it graded three pairs and silently dropped tb-huarong-dao on
'token budget exhausted: 255469/250000'.  A stop like that reports status partial rather than
error, so it costs a case instead of announcing itself.

The original manifest is left untouched: provenance of the win should not move under the
re-confirmation of it.

    python tools/make-state-win-confirmation.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "manifests" / "state-transition-semantic-max.json"
OUT = ROOT / "trials" / "manifests" / "state-transition-semantic-max-fresh.json"

CONFIRM_MAX_TOTAL_TOKENS = 120000


def main() -> None:
    manifest = json.loads(SOURCE.read_text(encoding="utf-8"))
    manifest["name"] = "state-transition-semantic-max-fresh"
    manifest["source"] = "trials/manifests/state-transition-semantic-max.json"
    manifest["note"] = (
        "Fresh-denominator re-confirmation of the session's only paired-runner win.  b753ceb7 "
        "graded state-step-59 'win' under adapter 2f1894ed at alpha -16, but with base_reused 3 "
        "(frozen denominator) on serve_sha 5c4a0a7a.  Every case here sets fresh_replay so both "
        "legs are generated now, and the ceiling is raised from 14000 to "
        f"{CONFIRM_MAX_TOTAL_TOKENS} because an undersized budget drops cases silently."
    )
    manifest["budget"] = {"max_total_tokens": CONFIRM_MAX_TOTAL_TOKENS}

    confirmed = 0
    for group in manifest.get("groups", []):
        for case in group.get("cases", []):
            case["fresh_replay"] = True
            confirmed += 1

    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.name}: {confirmed} case(s), fresh_replay on all of them, "
          f"max_total_tokens={CONFIRM_MAX_TOTAL_TOKENS}")
    # Report the EFFECTIVE ceiling, not the per-case field.  These cases carry no max_tokens of
    # their own -- it is set once at the top level (2400) and inherited, which is exactly how
    # trial b753ceb7's plan showed max_tokens 2400 per case.  Printing case.get('max_tokens')
    # read as None and made the manifest look unfinished.
    for group in manifest.get("groups", []):
        for case in group.get("cases", []):
            held = "held_out" if case.get("held_out") else "seen"
            per_case = case.get("max_tokens")
            effective = per_case or manifest.get("max_tokens")
            origin = "per-case" if per_case else "bundle default"
            print(f"  {case['id']:<26} max_tokens={effective} ({origin})  {held}")


if __name__ == "__main__":
    main()