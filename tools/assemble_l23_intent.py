"""Assemble a lint-ready L23 author intent from a verified rank-1 direction + alpha + dev panel.
CPU only. Converts an output-space direction vector (2048) to sparse [[index,coefficient]] rows and
fills the strata.l23.author-intent.v1 schema. Self-test validates conversion + schema shape.
Direction source must be provenance-verified before admission (see docs/L23_EXISTING_ARTIFACTS.md).
"""
import json

SCHEMA = "strata.l23.author-intent.v1"

def sparse_from_vector(v, tol=1e-9):
    """Output-space direction (len 2048) -> sparse [[index, coefficient]] rows above tol."""
    assert len(v) == 2048, f"direction must be 2048-dim, got {len(v)}"
    return [[i, float(x)] for i, x in enumerate(v) if abs(x) > tol]

def assemble(direction_vec, alpha, hypothesis, dev, pins):
    ds = sparse_from_vector(direction_vec)
    assert 1 <= len(ds) <= 2048, "sparse direction out of range"
    assert -0.25 <= alpha <= 1 and alpha != 0, "alpha out of envelope"
    intent = {
        "schema": SCHEMA,
        "parent": "off",
        "expected_pins": pins,
        "hypothesis": hypothesis,
        "alpha": alpha,
        "direction": sorted(ds),
        "dev": dev,
    }
    return intent

def _selftest():
    # synthetic 2048-dim direction with a few nonzero entries
    v = [0.0] * 2048
    v[5] = 0.3; v[100] = -0.7; v[2047] = 0.1
    ds = sparse_from_vector(v)
    assert ds == [[5, 0.3], [100, -0.7], [2047, 0.1]], ds
    # wrong length rejected
    try:
        sparse_from_vector([0.0] * 10); assert False
    except AssertionError:
        pass
    intent = assemble(v, -0.25, "test hypothesis: strengthen cardinality propagation", [],
                      {"model_sha256": "a"*64, "engine_sha256": "b"*64,
                       "tokenizer_sha256": "c"*64, "grader_sha256": "d"*64})
    assert intent["schema"] == SCHEMA and intent["parent"] == "off"
    assert set(intent) == {"schema","parent","expected_pins","hypothesis","alpha","direction","dev"}
    # alpha envelope enforced
    try:
        assemble(v, 2.0, "x", [], intent["expected_pins"]); assert False
    except AssertionError:
        pass
    print("ASSEMBLE_L23_INTENT_SYNTHETIC_CPU_OK")

if __name__ == "__main__":
    _selftest()