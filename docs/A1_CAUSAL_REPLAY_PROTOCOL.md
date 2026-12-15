# COMMIT/ABORT causal-replay protocol (operational prep for outcome A)

Ready-to-execute sequence for the exact native-prefix causal replay, used ONLY after the screen yields
>=2 same-branch errors of one type with the opposite branch clean PASS (NOMINATE). CPU prep now; no GPU
run, no repack of v3, no fit, no leader/weight/server change, no holdout. Plan ce2efe2a frozen; prompts
<=512 << HOT_CAP 8192 so prefix is length-feasible (no truncation of 40000/40000 Max).

## Legs (one resident process, state reset each time)

1. OFF base leg — record base logits + finish + usage; establish noise floor.
2. A/A noise legs (two identical OFF) — confirm within-process determinism; engine is non-deterministic
   between requests (ca4661f), so only within-process paired legs are valid.
3. Sham leg — own row of the SAME site (blk.23.attn_output.weight), scale-one encoding; must equal OFF
   bitwise (no effect). If sham == ON effect => reject (no selective effect).
4. ON leg — single substitution (the authored rank-1 factor); request-bound receipt applied==candidate on
   the SAME request; actual probe execution at the target position; logits differ from OFF at target.
5. OFF rollback leg — global off returns parent bitwise; base == rollback required.

## Reset + cut point

- State reset each leg to identical raw token prefix + model parent + position/chunk boundaries.
- Save native token IDs up to the FIRST wrong decision (do not re-tokenize the visible line).
- Diagnostic cut BEFORE serialization of the first wrong state version (not at first token boundary of
  the whole task, not at the final letter). If both versions are multi-token names, use a common prefix
  of the two local actions and evaluate the continuation entirely; do not compare first tokens with the
  same start.

## Evidence requirements

- Actual executions at the right place AND sham/rollback == OFF bitwise; violation => infrastructure
  (INFRA_CAPTURE_BLOCKED), not an effect.
- Margin useful for localization; the deciding factor is the executable/disassembled state version on
  rollout.
- Cross pair OFF/ON on an independent dev line + reverse order ONLY after proof (not single requests from
  multiple windows).

## Decision link

- Replay fixes target AND preserves mirror => selective effect confirmed (proceed to authorial candidate).
- Replay only changes logits, or sham gives same gain, or breaks mirror as constant strategy =>
  STOP_NO_SELECTIVE_EFFECT.
- This control is mechanism/causal evidence, NOT A1 and not a capability claim.