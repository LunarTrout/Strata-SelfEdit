"""Offline unit tests for runtime_identity.resolve_runtime/catalog (P0.1). No GPU, no live engine."""
import tempfile
import unittest
from pathlib import Path

import runtime_identity as ri


def _make_trunk():
    fd, path = tempfile.mkstemp(suffix=".gguf")
    with open(fd, "wb") as fh:
        fh.write(b"fake-trunk-bytes")
    return Path(path)


class ResolveRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.trunk = _make_trunk()
        ri._CATALOGS.clear()

    def tearDown(self):
        self.trunk.unlink(missing_ok=True)

    def test_matching_expected_trunk_resolves(self):
        status = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
                  "model_manifest": {"trunk_sha256": "sha-A", "geometry": (4096, 2048),
                                     "adapter_slots": (("23", "attn_output"),)}}
        ident = ri.resolve_runtime("http://x:8083", lambda _: status, expected_trunk=str(self.trunk))
        self.assertEqual(ident.trial_runtime, "rt-A")
        self.assertEqual(ident.trunk_sha256, "sha-A")
        self.assertEqual(ident.geometry, (4096, 2048))

    def test_mismatched_expected_trunk_rejected(self):
        status = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
                  "model_manifest": {"trunk_sha256": "sha-A"}}
        with self.assertRaises(ValueError):
            ri.resolve_runtime("http://x:8083", lambda _: status, expected_trunk="C:\\other\\model.gguf")

    def test_missing_trunk_path_rejected(self):
        with self.assertRaises(ValueError):
            ri.resolve_runtime("http://x:8083", lambda _: {"trial_runtime": "rt"})

    def test_incomplete_identity_rejected(self):
        status = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
                  "model_manifest": {}}  # no trunk_sha256 -> incomplete
        with self.assertRaises(ValueError):
            ri.resolve_runtime("http://x:8083", lambda _: status)

    def test_hash_mismatch_rejected(self):
        status = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
                  "model_manifest": {"trunk_sha256": "sha-A"}}
        with self.assertRaises(ValueError):
            ri.resolve_runtime("http://x:8083", lambda _: status, expected_trunk_sha256="sha-X")

    def test_no_dispatch_on_rejected_identity(self):
        # A downstream dispatch must not run when identity resolution is rejected (fail-closed).
        dispatched = []
        status = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
                  "model_manifest": {"trunk_sha256": "sha-A"}}
        try:
            ident = ri.resolve_runtime("http://x:8083", lambda _: status,
                                      expected_trunk_sha256="sha-X")
            dispatched.append(ident)
        except ValueError:
            pass
        self.assertEqual(dispatched, [])  # nothing dispatched on mismatch

    def test_catalog_keyed_by_runtime_and_trunk_sha(self):
        tensors = [type("T", (), {"name": "blk.23.attn_output.weight"})()]
        sA = {"trial_runtime": "rt-A", "trunk_path": str(self.trunk),
              "model_manifest": {"trunk_sha256": "sha-A"}}
        sB = {"trial_runtime": "rt-B", "trunk_path": str(self.trunk),
              "model_manifest": {"trunk_sha256": "sha-B"}}
        iA = ri.resolve_runtime("http://x:8083", lambda _: sA)
        iB = ri.resolve_runtime("http://x:8083", lambda _: sB)
        cA = ri.catalog(iA, lambda: tensors)
        cB = ri.catalog(iB, lambda: tensors)
        self.assertIsNot(cA, cB)
        self.assertIn("blk.23.attn_output.weight", cA)
        # same identity returns the cached catalog
        self.assertIs(ri.catalog(iA, lambda: tensors), cA)


if __name__ == "__main__":
    unittest.main()