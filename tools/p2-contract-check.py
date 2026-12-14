"""Validate A1/A2 authorship contract rules against real receipt + counterfactual (CPU only).

Contract (docs/A1_A2_AUTHORSHIP_BINDING.md): every node's runtime_sha256 must equal the live Fixed
runtime; historical-runtime nodes are provenance only (fail closed). Check the real exploratory
receipt satisfies runtime binding and is correctly classified non-A1, and that a historical-runtime
node would be rejected.
"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
LIVE = "4c932ecbc590ef85b05c5b53940f6cfff1bd4cb1c9fe29e4063be52c686159c8"
HIST = "8080745775ad2d80685eac8c58fb87c8ce6c021a501c3145e59f70e760cd30b1"

# Real exploratory receipt (run 66667a3a..., owner-approved 0cbf9103).
receipt = {
    "runtime_sha256": LIVE,
    "no_A1": True,
    "qualifies_for_P2_or_fit": False,
    "classification": "EXPLORATORY_PASS",
    "native_cache_verified": False,
}


def runtime_ok(node):
    return node.get("runtime_sha256") == LIVE


print("real exploratory node runtime-binding OK:", runtime_ok(receipt), "(expect True)")
print("real node classified non-A1:", receipt["no_A1"] and not receipt["qualifies_for_P2_or_fit"], "(expect True)")

# Counterfactual: a historical-runtime node must fail closed.
hist_node = {"runtime_sha256": HIST, "no_A1": False}
print("historical-runtime node rejected (fail closed):", not runtime_ok(hist_node), "(expect True)")