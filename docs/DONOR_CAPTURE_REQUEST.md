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
signature captured at diagnostic scale transfers to Max-scale behavior.
ANALYSIS (hypothesis, verify empirically): a PREFILL activation at position p is
determined by tokens 0..p; max_tokens is a generation (decode) budget and does not
change the prefill forward pass. So prefill activations are budget-INDEPENDENT, and a
diagnostic-scale capture should transfer to Max for the PREFILL signature. The budget
matters only for selecting PASS/FAIL OUTCOMES (decode), not for the prefill activation.
=> If confirmed, the scale-transfer risk is limited to outcome selection (same budget+grader
for the pair), not the activation capture. Verify by capturing the same prompt/position at
both envelopes once runs are allowed. If prefill activations DO differ by scale -> reject -> NO_ELIGIBLE_EDIT.

## Alternative route to u: built-in CAA tools (probe_activations + make_direction)
SelfEdit has a built-in Contrastive Activation Addition flow that derives the SAME
direction formula u = normalize(mean(positive) - mean(negative)) WITHOUT Astra's custom
patch: `probe_activations(prompts, label)` runs prompts and stores mean pre-edit output of
the editable layer as activation artifacts; `make_direction(positive_ids, negative_ids,
alpha)` computes u and writes the projector. Positive set = PASS cases (web_of_lies-0),
negative set = FAIL cases (web_of_lies-1). PREREQUISITES (currently NOT met): lease server
must run with STRATA_SELFEDIT_PROBE_MEAN=1 (engine_info shows lease_active=false) and GPU
prompt runs are needed (Vlad recently said not to open new GPU runs). Also captures the
editable layer (L23), whereas the donor hypothesis prefers a non-L23 GDN site — so this is
a fallback, not the primary route. If lease probe mode + runs are authorized, this yields u
directly; otherwise rely on Astra's registered donor patch.

## Derivation once captures arrive
u = normalize(mean(y_PASS) - mean(y_FAIL)) over >=2 distinct pairs (tools/derive_donor_u.py);
matching p = u^T y with threshold FIXED before independent controls; relative dose alpha
(displacement = d*|y|), swept on train; sign-invariant projection edit. Falsification:
anchor fails to separate donor pairs OR a control fails -> reject -> NO_ELIGIBLE_EDIT.

Goal preserved. Only Pi/project. No Goal/weights/server/limits/GPU/holdout change.