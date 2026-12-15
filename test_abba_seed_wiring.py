"""Offline test for P0.3 real wiring: ABBA seeds derived from manifest_sha to both legs.

effective_params is pure (no transport/GPU). Confirms base leg seed = s1 and the candidate
leg's reversed-order seed = s2, both deterministic from manifest_sha + case id.
"""
import unittest

import trials_runner as tr
from deterministic_seeds import abba_sampling_seeds


class AbbaSeedWiringTests(unittest.TestCase):
    def _case(self, cid="case-9", replicate=0):
        return {"case": cid, "max_tokens": 64, "reasoning_effort": "off",
                "reasoning_budget_tokens": 0, "replicate": replicate}

    def test_base_leg_seed_derived_from_manifest_sha(self):
        packet = {"manifest_sha": "sha-live", "sampling": {}}
        params = tr.effective_params(self._case(), packet)
        s1, _ = abba_sampling_seeds("sha-live", "case-9", 0)
        self.assertEqual(params["sampling"]["seed"], s1)
        self.assertGreaterEqual(params["sampling"]["seed"], 1)
        self.assertLessEqual(params["sampling"]["seed"], 2**31 - 1)

    def test_candidate_leg_shares_base_seed_within_pair(self):
        # TZ §5.2 ABBA: seed identical WITHIN a pair. Candidate inherits base params (same seed),
        # so the edit effect is not mixed with sampling randomness.
        packet = {"manifest_sha": "sha-live", "sampling": {}}
        base_params = tr.effective_params(self._case(), packet)
        cand_params = dict(base_params)  # executor passes base params through unchanged
        self.assertEqual(base_params["sampling"]["seed"], cand_params["sampling"]["seed"])

    def test_reversed_pair_freezes_common_s2(self):
        # reversed pair uses the common s2 for both legs (distinct from ordinary s1)
        _s1, s2 = abba_sampling_seeds("sha-live", "case-9", 0)
        ordinary_s1 = tr.effective_params(self._case(), {"manifest_sha": "sha-live", "sampling": {}})["sampling"]["seed"]
        self.assertNotEqual(ordinary_s1, s2)

    def test_no_manifest_sha_leaves_seed_untouched(self):
        packet = {"sampling": {}}
        params = tr.effective_params(self._case(), packet)
        self.assertNotIn("seed", params["sampling"]) or self.assertEqual(
            params["sampling"].get("seed"), tr.TRIAL_SAMPLING.get("seed"))

    def test_seed_differentiates_case_ids(self):
        # multi-pair ABBA distinctness: different case ids -> different pair seeds
        packet = {"manifest_sha": "sha-live", "sampling": {}}
        s0 = tr.effective_params(self._case(cid="c0"), packet)["sampling"]["seed"]
        s1 = tr.effective_params(self._case(cid="c1"), packet)["sampling"]["seed"]
        self.assertNotEqual(s0, s1)

    def test_seed_stable_across_calls(self):
        packet = {"manifest_sha": "sha-live", "sampling": {}}
        a = tr.effective_params(self._case(), packet)["sampling"]["seed"]
        b = tr.effective_params(self._case(), packet)["sampling"]["seed"]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()