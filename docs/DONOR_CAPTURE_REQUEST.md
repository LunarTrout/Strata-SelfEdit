# Donor capture request contract (offline prep — for owner/Astra to fill)

Purpose: specify EXACTLY what the registered donor capture mechanism (Astra
`donor_off_gdn_prefill.hpp`, Flight captures x=input_bits fp16 + y=base_output float
at a non-L23 `ssm_out` row) needs, so execution is immediate once it is registered.
Not runnable; no launch/register. Single PASS-FAIL contract per Vlad.

## Per-case Plan fields (from test_donor_off.cpp Flight/Plan)
- request (64 hex), nonce (32 hex), parent_sha (64 hex) — bind to retained process.
- prompt_ids_sha — exact rendered token IDs of the case (no re-render).
- layer (non-L23 GDN, e.g. 4), position (zero-based prefill pos < last token),
  chunk_first/chunk_end, token_at_row, cold_epoch, input_count, output_count, budget.
- consume callback receives Row{x fp16, y float, shas, done}.

## Pair
- FAIL anchor: web_of_lies-1 (bbeh-hard), 693 native IDs, FAIL robust within suite.
- PASS case: TBD — needs a same-suite stable PASS confirmed at the edit-evaluation
  budget (fresh runs; GPU runs currently not opened per Vlad). Name match across
  suites is NOT sufficient (short-ID collision: bbeh23 vs bbeh-hard time_arithmetic-0).

## Open question: scale/budget transfer
Donor capture envelope is diagnostic (kDiagnosticMax=8192); edit evaluation is Max
(40k/30k/10k). The "transferable prefill signature" hypothesis assumes the site
signature captured at diagnostic scale transfers to Max-scale behavior. This must be
verified (capture at both scales, or confirm signature stability) before treating the
donor u as valid for the Max-budget edit. If it does not transfer -> reject -> NO_ELIGIBLE_EDIT.

## Derivation once captures arrive
u = normalize(mean(y_PASS) - mean(y_FAIL)) over >=2 distinct pairs (tools/derive_donor_u.py);
matching p = u^T y with threshold FIXED before independent controls; relative dose alpha
(displacement = d*|y|), swept on train; sign-invariant projection edit. Falsification:
anchor fails to separate donor pairs OR a control fails -> reject -> NO_ELIGIBLE_EDIT.

Goal preserved. Only Pi/project. No Goal/weights/server/limits/GPU/holdout change.