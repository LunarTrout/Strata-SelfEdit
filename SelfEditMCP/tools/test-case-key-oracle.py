"""Control: must a change to a case's ORACLE change its cache key?

Why this exists. Trial 46d2f418e464cef2df59a898 was submitted specifically to re-take frontier verdicts
after de_app() was applied to their test code -- and four of its five cases came back cached:true with
base_reused 4. The re-measurement retired none of the stale verdicts because case_key never hashed
`oracle`: two defs of that function sit in trials_runner.py, the older one includes oracle in its payload
and the newer one does not, and the newer shape won. So a fixed test looked identical to the cache that
held the pre-fix result.

This is the third multi-line `python -c` lost today to the same console quirk (it prints nothing at all),
which is why the control is a file rather than an inline snippet.

Usage:  python tools/test-case-key-oracle.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    from trials_runner import case_key

    params = {"max_tokens": 24000, "reasoning_effort": "max",
              "reasoning_budget_tokens": 24000, "sampling": {}}
    identity = {"serve_sha": "092d68c32ff5f6e1"}
    base_case = {"driver": "workspace", "input": {"task": "solve it"},
                 "oracle": {"tests_code": "assert 1 == 1"}, "max_tokens": 24000}

    failures = []

    def key(case):
        return case_key(case, "qwen4-35b-a3b-q4km", "http://127.0.0.1:8083", params, identity, None)

    plain = key(base_case)
    cases = [
        ("oracle tests_code changed", dict(base_case, oracle={"tests_code": "assert 1 === 1"})),
        ("oracle files added", dict(base_case, oracle={"tests_code": "assert 1 == 1",
                                                       "files": {"extra.py": "x = 1"}})),
        ("input changed", dict(base_case, input={"task": "solve it differently"})),
    ]
    for label, mutated in cases:
        differs = key(mutated) != plain
        print(f"{'ok   ' if differs else 'FAIL '} {label} -> {'key differs' if differs else 'KEY IDENTICAL'}")
        if not differs:
            failures.append(label)

    # max_tokens is deliberately NOT varied here. The first version mutated case['max_tokens'] and
    # reported KEY IDENTICAL -- a defect in the test, not the code: case_key reads
    # (params or {}).get('max_tokens', case.get('max_tokens')), so params wins whenever it is present.
    # The knob that matters is therefore params, checked separately below.
    other_params = dict(params, max_tokens=48000)
    varies = case_key(base_case, "qwen4-35b-a3b-q4km", "http://127.0.0.1:8083",
                      other_params, identity, None) != plain
    print(f"{'ok   ' if varies else 'FAIL '} params.max_tokens changed -> "
          f"{'key differs' if varies else 'KEY IDENTICAL'}")
    if not varies:
        failures.append("params.max_tokens")

    # And the field must still be part of the key when nothing else moved: repeat stability.
    stable = key(base_case) == plain
    print(f"{'ok   ' if stable else 'FAIL '} same case hashes identically twice -> "
          f"{'stable' if stable else 'UNSTABLE'}")
    if not stable:
        failures.append("repeat stability")

    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
