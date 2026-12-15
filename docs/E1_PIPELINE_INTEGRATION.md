# E1 pipeline integration (assembler -> compiler, synthetic CPU)

- `assemble_factored_intent.py` selftest: `ASSEMBLE_FACTORED_INTENT_SYNTHETIC_CPU_OK`.
- `l23_compile.py`: 7 unittest OK (incl `test_exact_factors_and_deterministic_rebuild`, `test_projector_cannot_be_substituted`, `test_negative_controls`); SHA256SUMS 0 mismatches.
- **End-to-end chain (`tools/e1_chain_test.py`): assemble() output accepted by compile CLI -> `COMPILED_CPU_NOT_ADMITTED`, child_frobenius=0.5, total_rank=1, manifest_sha256=60c680a3… => assembler->compiler integration CONFIRMED on synthetic factors.**
- Schemas align: both `strata.astra.l23.author-intent.v1`; tensor `blk.23.attn_output.weight`; lefts 2048 / rights 4096 / rank<=4; operation unconditional_factored.

Status: E1 pipeline plumbing READY for REAL factors when an admitted capture arrives. This is NOT a real edit (synthetic factors; b7e73f6e/c0cff4dd are negative controls). No GPU/launch; code/mode of Astra tools not changed (chain test is my own integration harness in SelfEditMCP/tools).