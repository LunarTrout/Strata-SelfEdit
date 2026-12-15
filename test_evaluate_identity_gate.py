"""Transport-substituted test on the REAL entrypoint (trials_runner.evaluate): P0.1 identity gate.

No GPU. Substitutes trials_runner.http; asserts a mismatched/incomplete runtime identity is
rejected BEFORE any generation request is dispatched (0 generation calls).
"""
import unittest

import trials_runner as tr

_GEN_PATHS = ("chat", "generate", "completion", "invoke")


class IdentityGateTests(unittest.TestCase):
    def setUp(self):
        self._orig_http = tr.http
        self.calls = []

    def tearDown(self):
        tr.http = self._orig_http

    def _install(self, status_payload):
        def fake_http(server, path, body=None, token=None, timeout=None, headers=None):
            self.calls.append(path)
            if path == "/v1/status":
                return 200, status_payload
            return 200, {}
        tr.http = fake_http

    def test_mismatch_rejected_before_generation(self):
        self._install({"engine": "e", "trial_runtime": "rt",
                       "trial_defaults_digest": "a" * 64,
                       "model_manifest": {"trunk_sha256": "sha-A"}})
        packet = {"server": "http://x:8083", "model": "m",
                  "expected_trunk_sha256": "sha-X", "cases": []}
        with self.assertRaises(ValueError):
            tr.evaluate(packet)
        gen = [p for p in self.calls if any(g in p for g in _GEN_PATHS)]
        self.assertEqual(gen, [])  # zero generation requests on mismatch

    def test_incomplete_identity_rejected_before_generation(self):
        self._install({"engine": "e", "trial_runtime": "rt",
                       "trial_defaults_digest": "a" * 64})  # no trunk_sha256
        packet = {"server": "http://x:8083", "model": "m", "cases": []}
        with self.assertRaises(ValueError):
            tr.evaluate(packet)
        gen = [p for p in self.calls if any(g in p for g in _GEN_PATHS)]
        self.assertEqual(gen, [])

    def test_matching_identity_passes_gate(self):
        self._install({"engine": "e", "trial_runtime": "rt",
                       "trial_defaults_digest": "a" * 64,
                       "model_manifest": {"trunk_sha256": "sha-A"}})
        ident = tr.build_identity("http://x:8083", "m", expected_trunk_sha256="sha-A")
        self.assertTrue(ident["status_ok"])


if __name__ == "__main__":
    unittest.main()