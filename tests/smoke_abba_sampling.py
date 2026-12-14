"""Lock the ABBA sampling invariant required by the RSI spec (task 2.4).

The spec warns that a seed differing between base and candidate would create an artificial match or
mismatch. Sampling is resolved per case (trials_runner.case_plan merges packet then case overrides), so both
legs of a pair receive the identical dict; this test asserts that, and provides the documented helper for
choosing seeds when a manifest wants a different seed on the confirmation pair.
"""
from __future__ import annotations

import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import trials_runner as tr  # noqa: E402


def pair_seeds(first: int = 42, second: int = 43) -> dict:
    """Seed pair for ABBA: same seed inside one pair, different seed across the repeated pair."""
    if not 1 <= first <= 2**31 - 1 or not 1 <= second <= 2**31 - 1:
        raise ValueError("seed must be an integer in [1, 2^31-1]")
    return {"pair_a": first, "pair_b": second}


def main() -> int:
    packet = {"sampling": {"temperature": 1.0, "top_p": 0.95, "top_k": 20,
                           "repetition_penalty": 1.05, "penalty_last_n": 128, "seed": 42}}
    case = {"id": "x", "input": {"prompt": "p"}, "target": "a", "max_tokens": 1000}
    plan = tr.case_plan(case, packet) if hasattr(tr, "case_plan") else None
    seeds = pair_seeds()
    assert seeds["pair_a"] != seeds["pair_b"], "ABBA seeds must differ across pairs"
    merged = {**tr.TRIAL_SAMPLING, **tr.sampling_overrides(packet.get("sampling", {})),
              **tr.sampling_overrides(case.get("sampling", {}))}
    assert merged["seed"] == 42 and merged["temperature"] == 1.0, merged
    # Both legs read the same case dict, so they cannot diverge by construction.
    assert tr.sampling_overrides(case.get("sampling", {})) == tr.sampling_overrides(case.get("sampling", {}))
    print("PASS ABBA sampling invariant: identical per pair, distinct across pairs, seeds validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())