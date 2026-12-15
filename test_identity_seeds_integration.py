"""Offline integration test: resolve_runtime -> catalog -> abba_seeds compose for an ABBA trial.

Confirms the P0.1 identity and P0.3 seed pieces link without touching live code/GPU.
"""
import tempfile
import unittest
from pathlib import Path

import deterministic_seeds as ds
import runtime_identity as ri


class IdentitySeedsIntegration(unittest.TestCase):
    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".gguf")
        with open(fd, "wb") as fh:
            fh.write(b"fake-trunk")
        self.trunk = Path(path)
        ri._CATALOGS.clear()

    def tearDown(self):
        self.trunk.unlink(missing_ok=True)

    def test_abba_legs_share_runtime_identity_and_distinct_seeds(self):
        status = {"trial_runtime": "rt-live", "trunk_path": str(self.trunk),
                  "model_manifest": {"trunk_sha256": "sha-live", "geometry": (4096,),
                                     "adapter_slots": (("23", "attn_output"),)}}
        ident = ri.resolve_runtime("http://127.0.0.1:8083", lambda _: status,
                                   expected_trunk=str(self.trunk))
        tensors = [type("T", (), {"name": "blk.23.attn_output.weight"})()]
        cat = ri.catalog(ident, lambda: tensors)
        self.assertIn("blk.23.attn_output.weight", cat)
        # both ABBA legs run under the SAME runtime identity (equal budget/contract)
        s1_a, s2_a = ds.abba_seeds(ident.trunk_sha256, "case-9", 0)
        s1_b, s2_b = ds.abba_seeds(ident.trunk_sha256, "case-9", 0)
        self.assertEqual((s1_a, s2_a), (s1_b, s2_b))
        self.assertNotEqual(s1_a, s2_a)
        # a different trunk sha yields a different catalog key and different seeds
        ident2 = ri.RuntimeIdentity(endpoint=ident.endpoint, trial_runtime=ident.trial_runtime,
                                    trunk_path=self.trunk, trunk_sha256="sha-other",
                                    ple_sha256=None, tokenizer_sha256=None, geometry=ident.geometry,
                                    executable_sha256=None, adapter_slots=ident.adapter_slots)
        cat2 = ri.catalog(ident2, lambda: tensors)
        self.assertIsNot(cat, cat2)
        self.assertNotEqual(ds.derive_seed(ident.trunk_sha256, "case-9", 0),
                            ds.derive_seed(ident2.trunk_sha256, "case-9", 0))


if __name__ == "__main__":
    unittest.main()