"""Assemble a factored L23 author-intent for l23_compile.py (schema strata.astra.l23.author-intent.v1).
CPU only. The compiler needs EXPLICIT lefts (rows of 2048) + rights (rows of 4096), rank<=4,
unconditional blk.23.attn_output.weight. Sparse projector direction+alpha is NOT accepted by the
compiler, so this assembler produces the factored form. Authorship of the factor numbers = Qwen;
valid factors must come from an admitted capture/fit (b7e73f6e/c0cff4dd are negative controls).
"""

SCHEMA = "strata.astra.l23.author-intent.v1"
TENSOR = "blk.23.attn_output.weight"
MAX_RANK = 4

def assemble(lefts, rights, hypothesis, sources, parent=None):
    assert len(lefts) == len(rights), "rank mismatch lefts/rights"
    assert 1 <= len(lefts) <= MAX_RANK, f"rank must be 1..{MAX_RANK}"
    for L in lefts:
        assert len(L) == 2048, f"left must be 2048-dim, got {len(L)}"
    for R in rights:
        assert len(R) == 4096, f"right must be 4096-dim, got {len(R)}"
    assert isinstance(hypothesis, str) and 20 <= len(hypothesis.strip()) <= 2000
    return {
        "schema": SCHEMA,
        "tensor": TENSOR,
        "operation": "unconditional_factored",
        "hypothesis": hypothesis.strip(),
        "sources": sources,
        "parent": parent,
        "lefts": lefts,
        "rights": rights,
    }

def _selftest():
    L = [[0.0]*2048 for _ in range(1)]; R = [[0.0]*4096 for _ in range(1)]
    L[0][0] = 0.5; R[0][0] = -0.25
    intent = assemble(L, R, "test: strengthen cardinality propagation at L23 QSA", [])
    assert intent["schema"] == SCHEMA and intent["tensor"] == TENSOR
    assert intent["operation"] == "unconditional_factored"
    assert len(intent["lefts"][0]) == 2048 and len(intent["rights"][0]) == 4096
    # rank>4 rejected
    try:
        assemble([[0.0]*2048]*5, [[0.0]*4096]*5, "x"*30, []); assert False
    except AssertionError:
        pass
    # wrong dim rejected
    try:
        assemble([[0.0]*100], [[0.0]*4096], "x"*30, []); assert False
    except AssertionError:
        pass
    print("ASSEMBLE_FACTORED_INTENT_SYNTHETIC_CPU_OK")

if __name__ == "__main__":
    _selftest()