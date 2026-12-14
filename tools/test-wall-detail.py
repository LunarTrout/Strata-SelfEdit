"""Control for trials_runner.wall_detail: each combination must name its own limit.

Why this exists. Trial 8b5b01d07f66a90123ef02fb raised tb-feal-linear's ceiling from 24000 to 48000, the
verdict stayed invalid and completion merely grew from 6696 to 11410 -- because the wall that fired is
per REQUEST (generate.cpp's DONE line reports stop|length|cancel|nonfinite for one generation), while
the manifest tunes an AGGREGATE that never bound. Nothing in the artifact said so: wall_source only
reports whether the aggregate was inferred. This helper names the limit instead, and because run_leg
performs an HTTP request it could not be exercised without a live engine, the derivation lives here as
a pure function that this test can pin.

Usage:  python tools/test-wall-detail.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

EXPECTED = [
    ((True, False), "per_request_output_allowance"),
    ((False, True), "aggregate_reasoning_budget"),
    ((True, True), "per_request_and_aggregate"),
    ((False, False), "none"),
]


def main() -> int:
    from trials_runner import wall_detail

    failures = []
    for (truncated, counted), expected in EXPECTED:
        got = wall_detail(truncated, counted)
        ok = got == expected
        print(f"{'ok   ' if ok else 'FAIL '} wall_detail({truncated}, {counted}) -> {got}"
              f"{'' if ok else f' (expected {expected})'}")
        if not ok:
            failures.append(f"wall_detail({truncated}, {counted}) == {got}")

    # Every answer must be a stable string, never None, so a reader can branch on it.
    unstable = [str(wall_detail(t, c)) for t, c in EXPECTED
                if not isinstance(wall_detail(t, c), str) or not wall_detail(t, c)]
    print(f"{'ok   ' if not unstable else 'FAIL '} all four answers are non-empty strings"
          + ("" if not unstable else f" -> {unstable}"))
    if unstable:
        failures.append("non-string or empty answers")

    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
