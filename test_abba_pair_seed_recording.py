"""Fake-driver test through the REAL trials_runner.evaluate: records actually-passed leg seeds.

No GPU. Substitutes the leg executor and transport; asserts the ABBA pair shares one seed
(TZ §5.2: seed identical within a pair), built by evaluate — not hand-constructed cand_params.
"""
import tempfile
import unittest
from pathlib import Path

import trials_runner as tr


class AbbaPairSeedRecording(unittest.TestCase):
    def setUp(self):
        self._orig = (tr.run_bound_leg, tr.http, tr.free_ram_gb, tr.ROOT, tr.load_json)
        self.seeds = []
        tr.free_ram_gb = lambda: 32.0
        # temp ROOT with a placeholder adapter artifact so validate_packet's is_file() passes
        self._tmp = Path(tempfile.mkdtemp())
        (self._tmp / "adapters").mkdir()
        (self._tmp / "adapters" / "cand.json").write_text('{"id":"cand"}', encoding="utf-8")
        tr.ROOT = self._tmp
        tr.load_json = lambda p: {"id": "cand", "kind": "strata.selfedit.adapter"}

    def tearDown(self):
        tr.run_bound_leg, tr.http, tr.free_ram_gb, tr.ROOT, tr.load_json = self._orig
        import shutil
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_pair_shares_one_seed_through_evaluate(self):
        def fake_run_bound_leg(server, model, case, params, adapter_id, summary):
            self.seeds.append(params.get("sampling", {}).get("seed"))
            return {"output": "42", "usage": {"total_tokens": 5}, "adapter_ok": True,
                    "adapter_echo": [adapter_id or "off"], "adapter_proof": ["fake"],
                    "budget_wall": False}

        def fake_http(server, path, body=None, token=None, timeout=None, headers=None):
            if path == "/v1/status":
                return 200, {"engine": "e", "trial_runtime": "rt",
                             "trial_defaults_digest": "a" * 64,
                             "model_manifest": {"trunk_sha256": "sha-live"}}
            if path == "/v1/adapter-leases":
                return 200, {"lease_token": "tok"}
            return 200, {"max_output": 4096, "efforts": ["off", "max"]}

        tr.run_bound_leg = fake_run_bound_leg
        tr.http = fake_http
        packet = {
            "server": "http://x:8083", "model": "m", "manifest_sha": "sha-live",
            "adapter": "cand", "budget": {"max_total_tokens": 1000}, "max_seconds": 0,
            "cases": [{"case": "c0", "driver": {"id": "prompt"}, "input": {"prompt": "hi"},
                       "graders": [{"id": "exact_answer"}], "oracle": {"answer": "42"},
                       "max_tokens": 64, "reasoning_effort": "off", "reasoning_budget_tokens": 0,
                       "fresh_replay": True}],
        }
        tr.evaluate(packet)
        # base leg + candidate leg of the one pair; both must carry the SAME seed
        self.assertGreaterEqual(len(self.seeds), 2)
        self.assertEqual(self.seeds[0], self.seeds[1])
        self.assertIsNotNone(self.seeds[0])


if __name__ == "__main__":
    unittest.main()