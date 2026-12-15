# E1 factor derivation spec (capture -> factored lefts/rights; prep for admitted capture)

Ties the E1 link that is currently external: given an ADMITTED capture at L23 QSA `blk.23.attn_output.weight` (input 4096 -> output 2048) for >=2 preselected DISTINCT natural PASS/FAIL pairs under same budget+grader (donor train), derive the factored edit. Author supplies METHOD; captures supply NUMBERS. No GPU/run/holdout.

## Derivation steps
1. **Contrast direction u**: from output-side deltas (y_PASS - y_FAIL) per authorial criterion (`tools/derive_donor_u.py`). Sign-per-task REMOVED — u <-> -u is invariant for y - alpha*u*(u^T y).
2. **Factor into lefts/rights**: lefts = 2048-dim (output side), rights = 4096-dim (input side), rank <= 4 (MAX_RANK), via low-rank structure of the delta mapping; assemble via `tools/assemble_factored_intent.py` (schema `strata.astra.l23.author-intent.v1`, operation unconditional_factored). Verified chain: assemble -> compile -> COMPILED_CPU_NOT_ADMITTED (`E1_PIPELINE_INTEGRATION.md`).
3. **Dose alpha**: RELATIVE (displacement = d*|y|), swept on TRAIN set (`tools/select_relative_alpha.py`), NOT on test/held-out panel.
4. **Compile + pack**: `l23_compile.py` (7 unittest OK) -> packer roundtrip (`test_packer_compat`) -> native smoke needs engine run (external).

## Boundaries
- Factors MUST come from an ADMITTED capture; `b7e73f6e`/`c0cff4dd` are NEGATIVE CONTROLS (not a valid factor source); no synthetic factors presented as a real edit.
- Held-out blind panel evaluated separately (immutable grader, equal Max budget, protected-regression guard = separate STOP); never choose cases/factors using candidate results.
- Prefill activations are budget-independent; capture can be at diagnostic scale, but edit evaluation is Max (40k/30k/10k).

Status: method spec only. Actual factors require owner-approved capture + native-provenance prefix token IDs + exact GEN join (external). No GPU/run/holdout touched; author supplies no numbers without admitted capture.