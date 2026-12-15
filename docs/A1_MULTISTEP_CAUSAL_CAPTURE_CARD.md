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