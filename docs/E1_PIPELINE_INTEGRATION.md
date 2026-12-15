# E1 pipeline integration (assembler -> compiler, synthetic CPU)

- `assemble_factored_intent.py` selftest: `ASSEMBLE_FACTORED_INTENT_SYNTHETIC_CPU_OK`.
- `l23_compile.py`: 7 unittest OK (incl `test_exact_factors_and_deterministic_rebuild`, `test_projector_cannot_be_substituted`, `test_negative_controls`); SHA256SUMS 0 mismatches.
- **End-to-end chain (`tools/e1_chain_test.py`): assemble() output accepted by compile CLI -> `COMPILED_CPU_NOT_ADMITTED`, child_frobenius=0.5, total_rank=1, manifest_sha256=60c680a3… => assembler->compiler integration CONFIRMED on synthetic factors.**
- Schemas align: both `strata.astra.l23.author-intent.v1`; tensor `blk.23.attn_output.weight`; lefts 2048 / rights 4096 / rank<=4; operation unconditional_factored.

Status: E1 pipeline plumbing READY for REAL factors when an admitted capture arrives. This is NOT a real edit (synthetic factors; b7e73f6e/c0cff4dd are negative controls). No GPU/launch; code/mode of Astra tools not changed (chain test is my own integration harness in SelfEditMCP/tools).

Smoke boundary: `verify_native_factor_smoke.py` decodes NATIVE T/DONE output lines from an actual engine run (checks selfedit_gpu/selfedit_factors/selfedit_id/selfedit_factor_io witnesses against a Pin); it does NOT consume the compiled pack directly. So the full assemble->compile->smoke chain STOPS at compile offline — the smoke step requires a native engine run (GPU/owner-approved). The smoke decoder itself is unit-tested (test_verify_native_factor_smoke 3 OK). E1 plumbing confirmed offline up to COMPILED_CPU_NOT_ADMITTED; live smoke application is external.

Full E1 plumbing confirmed offline: assembler selftest OK -> compiler 7 unittest OK + chain COMPILED_CPU_NOT_ADMITTED -> smoke-decoder 3 unittest OK (test_on_off, test_mismatch_and_incomplete, test_wrong_exit_or_false_scope_rejected). ONLY the native engine run producing T/DONE lines for the smoke decoder is external (GPU/owner-approved). Every offline-verifiable E1 component passes.

Packer compatibility: `test_packer_compat` 1 OK (`test_roundtrip_actual_packer_and_verified_parent` — compiled adapter roundtrips through the actual repo packer + verified parent); `test_rank4_cli` exit 0. E1 offline verification now spans assembler -> compiler -> packer-roundtrip -> smoke-decoder, all pass.