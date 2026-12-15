# L23 edit mechanism: factored compiler (Astra, CPU-verified)

Source: `Strata_L23_Factored_CPU_Staging_20261215/Strata_L23_Factored_CPU_Compiler_20261215.zip` (`l23_compile.py`). CPU-only; does not start engine/contact Pi/load weights/write leader/submit trial/run bench.

## Independently verified (this session, CPU)
`python -B -m unittest -v` → 9 tests OK, incl `test_projector_cannot_be_substituted`, `test_negative_controls`, `test_exact_full_rank4_roundtrip`. NativeFactorSmoke verify-offline.log ends `NATIVE_EXACT_FACTOR_SMOKE_FULL_EXE_LINK_OK_NOT_EXECUTED` (link OK, not run; GPU needs separate owner approval). Smoke decoder `verify_smoke` independently CPU-verified this session: 3 tests OK (`test_on_off` ranks 0/1/4, `test_wrong_exit_or_false_scope_rejected`, `test_mismatch_and_incomplete`) — accepts correct ON/OFF factor pins, rejects wrong exit/scope/mismatch/incomplete/pin changes.

## Input format (corrects earlier framing)
- Edit = FACTORED rank-many update: explicit `lefts` (rows of 2048) + `rights` (rows of 4096), rank ≤ 4, unconditional `blk.23.attn_output.weight` (4096→2048). Policy pins model/runtime/trunk SHA + Frobenius caps.
- The sparse-projector intent (`l23_author_intent.py`, direction+alpha) is NOT compatible: "guessing the right factor from the left direction is invalid"; compiler refuses sparse directions and projector alpha. So `assemble_l23_intent.py` (sparse) does not feed this compiler.
- `b7e73f6e` and `c0cff4dd` are NEGATIVE CONTROLS, refused in inputs (matches Vlad).

## Remaining blocker
Valid factor source: the compiler needs legitimate lefts/rights (from a real fit/capture), not a bare direction. No valid offline factor source currently exists (b7e73f6e dropped). A direction alone is insufficient. Next engineering files from Astras expected to address the admissible factor origin.