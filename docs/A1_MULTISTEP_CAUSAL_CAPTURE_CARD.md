# Causal capture acceptance card: multistep_arithmetic-0 (A1 primary, B2 repeat)

Status: ACCEPTANCE CARD only — not run. No GPU/weights/server/holdout/Goal change. Grounded in Astra checker `RSI_FA4F08B_ArithmeticAudit_staging/audit_multistep_arithmetic_dev.py` (SHA 1e176b68…, 7 checks) + existing OFF runs T21/T5. Result kept in Pi + local journal; no external sending.

## Independent reference (checker-computed)
A=20, B=21, C=6 → A+B-C = 35 (== oracle). a1_oracle = 7 (first A step value). Claim class: PUBLIC_DEV_VISIBLE_OPERATOR_DIVERGENCE_NOT_NATIVE_CAUSAL.

## Primary target: A1
- Operation `-4 -!! 3`. Oracle fold = 7. Observed: T21 base → 4; T5 base → 10. Error type: incorrect_compound_fold. Earliest verified arithmetic error in both OFF branches (checker `earliest_verified_arithmetic_error`).

## Repeat: B2
- `-><` decomposition confused in both OFF branches. Reference `-19 >< 10 = -9`. Checker flags: base_17_b21_last_operation_was_reordered_not_omitted=True; visible_b_error_does_not_assert_first_global_model_error=True (B error is not asserted as the first global model error).

## Verifiable action (mechanism chosen/justified by Qwen)
Decompose compound operator tokens into primitives (`!`,`#`,`>`,`<`,`+`,`-`,`*`,`&`,`~`,`@`) and fold LEFT-to-right with the SAME right operand b (notation `a <op1><op2> b` = `(a op1 b) op2 b`). A1/B2 failures are primitive-decomposition/fold errors, so the causal intervention targets the step-wise fold at a computation-governing site (non-L23 GDN ssm_out / QSA attn_output, rank<=4).

## Independent dev control
NONE ready. Checker: fit_ready_independent_cases=0, same_native_state_pair_available=False, native_prefix_position_and_activation_available=False. EXACT MISSING OBSERVATION: a native-prefix causal capture (position + activation at the target site) on a matched OFF pair for this case — unavailable without the P01-admitted GPU leg; no correct donor exists in current data. Do not enumerate other PASSes.

## FAIL conditions
- sham == ON effect → STOP_NO_SELECTIVE_EFFECT.
- Effect only in logits (no executable/disassembled state change) → reject.
- No autonomous win on fresh dev at equal budget, or any regression → block publication.
- Unmatched budget/ceiling: old runs 8192 vs 4096 differ → NOT a matched pair; must use matched Max budget.
- Prefix > HOT_CAP 8192, or truncation/budget_wall → INFRA_CAPTURE_BLOCKED, not an effect.

## Plan after separate P01 admission
Native capture + one matched Max: OFF / A/A / sham / ON / OFF rollback (per docs/A1_CAUSAL_REPLAY_PROTOCOL.md). Before admission: no new GPU run, weights, server, holdout, Goal change. Astras write the engineering code; Qwen chooses/justifies the mechanism.

## Astra kit mapping (f885caa) — ready observations vs native fields to capture on first admitted experiment

Contract: observational donor for direction is SEPARATE from causal A/A→sham→ON→rollback on the same native prefix. Native A0 is OFF-only; existing L23 proof does NOT cover the chosen non-L23 site/action. Format scorer is diagnostic only; frozen scorer untouched.

| Component | Ready observations (already available) | Native fields to capture on 1st admitted experiment | Gate |
|---|---|---|---|
| verify_legs.py (16/16 CPU) | 6-leg contract: same resident + exact native LE-u32[:cut]≤8192; OFF/A/A/sham(own-row scale-one)/rollback bitwise; rejects mismatched runtime/image/parent/PID-birth, shifted/reconstructed prefix, chunk-boundary change, budget/terminal mismatch, duplicates, stale verdicts. Budget: effective 40000/30000+10000 reserve (comparative); 40k/40k separate diagnostic. | Device readback at the EXACT target site (non-L23 GDN ssm_out / QSA attn_output) for the A1 operation; drain/terminal per ordered leg; unchanged post-normalization effective budget excluding retry/recovery; independent oracle decoding the whole emitted committed operation (not logits/first-token/model-reported correctness/rendered guess). | INFRA_CAPTURE_BLOCKED (unarmed; --status exit 4) |
| collect_paired_states.py | Front door: no --run/request/callback; production_status only. | P01 in-process registrar attestation of retained one-resident image/profile/birth/startup + true FIFO; native producer export of original prefix up to designated action (observed final consumed index + all chunk ends). | unarmed (exit 4) |
| build_direction.py (CPU draft) | Formula u=normalize(mean(y_bad−y_correct)); y'=y−αu(uᵀy) (NOT y+αu); rank-1 = output-space projector, not serialized ΔW. Card grounding: A1 oracle 7 (primitives −4−3=−7 → !3=10 → !3=7), observed 4(T21)/10(T5); B2 ref −19><10=−9. | Independent, stored, naturally produced strict correct + incorrect captures of the declared parent in ONE resident engine (observational donor). Identical cold OFF cannot yield two different before-rows → need naturally distinct donor histories with independent provenance. | NO_DIRECTION (NO_INDEPENDENT_ADMITTED_NATIVE_NATURAL_CORRECT_DONOR) |
| make_diagnostic_bundle.py | Preview clones target exactly (different IDs only) + one distinct control; all fresh_replay=true; reservation = 2 target comparison+reverse-confirm pairs + 2 control legs. stable-fail-three final_line/off left untouched. | Prospective exact_answer registration (strata.a1.prospective_diagnostic_registration.v1, trusted digest) + distinct public retained control that PASSED the unchanged official scorer on same runtime/parent/effective params with engine proof (no cache/budget/transport failure). manifest_ref=null in private folder. | NO_BUNDLE (NO_PROSPECTIVE_FROZEN_EXACT_ANSWER_REGISTRATION_WITH_STRICT_MATCHED_CONTROL) |
| Card A1/B2 (grounding) | Independent ref A=20,B=21,C=6→35 (checker exit 0); a1_oracle=7; A1 wrong 4/10; B2 ->< confused; case SHA-bound (bench/bbeh23.json + stable-fail-three manifest). | Native prefix+position+activation at the chosen non-L23 site for A1 (and B2 repeat); committed-action bytes + mirror artifact bound to exact native emission/receipt. | ready to capture after P01 |

Alpha remains null/unproven until an author-selected dose is pinned on the same train-only direction with 95% lower margin clearing all other measured upper intervals and the A/A noise upper bound. No fit/sweep/publish before separate P01 admission.

## First admitted experiment runbook (turnkey, after separate P01)
1. P01 in-process registrar attests one-resident image/profile/birth/startup + true FIFO; native producer exports original prefix up to the designated A1 action (observed final consumed index + all chunk ends, LE-u32[:cut], cut<=8192).
2. Capture at the chosen NON-L23 site (GDN ssm_out / QSA attn_output, rank<=4): device readback before/after, input fp16, logits, emitted bytes, committed action + mirror artifact — per leg.
3. verify_legs 6 legs: OFF base -> A/A (aa1, aa2) -> sham (own-row scale-one) -> ON (authored factor) -> OFF rollback; require bitwise A/A/sham/rollback == base; check sham/ON target + mirror preservation.
4. Observational donor (SEPARATE from causal legs): independently admitted natural correct+incorrect captures of the declared parent in one resident engine -> build_direction (u=normalize(mean(y_bad-y_correct)); y'=y-alpha*u*(u^T y); alpha train-only gated).
5. make_diagnostic_bundle: prospective exact_answer registration + distinct control that passed the unchanged official scorer on same runtime/parent/params; submit_trial promotion=diagnostic (wait_seconds 0).
6. FAIL boundaries per card: sham==ON effect / logits-only / regression / unmatched ceiling (8192 vs 4096) / prefix>HOT_CAP / truncation => STOP or INFRA, not an effect.