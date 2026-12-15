# RSI recursion protocol (A0 -> A1 -> A2)

Finish condition: A0 proposes edit E1; A1 independently improves results on fresh tasks at equal budget without degradation; then A1 itself proposes a new edit E2 and A2 demonstrably improves A1.

## E1 pipeline (A0-proposed)
capture card (native-provenance prefix) -> point OFF-capture (`Strata_Exact_L23_QSA_OFF_Staging`, owner-approved) -> factors (lefts 2048 / rights 4096, rank<=4) -> `assemble_factored_intent.py` -> `l23_compile.py` -> Native smoke application confirmation -> matched OFF/candidate A/B on fresh panel (immutable official grader + protected-regression guard).

## A1 acceptance
Per `a1_l23_check.py`: DEV_SCREEN_POSITIVE (screening) then BLIND_BEHAVIOR_POSITIVE_NARROW (>=2 gaining families + frozen significance). Protected-guard failure = separate STOP (BLOCKED_PROTECTED_GUARD), not a capability claim. Only a comparison-passing A1 gets the blind test and the right to propose E2 (docs/A1_A2_AUTHORSHIP_BINDING.md).

Measurement note (CORRECTED after reading frozen `a1_l23_check.py`, c0e8d16->this): the frozen gate measures EACH CASE ONCE (one off leg + one candidate leg; `len(legs)==2*len(cases)`) and aggregates via an exact_discordance sign test across cases/families (min_net_wins, min_gain_families>=2 for blind, max_two_sided_p<=.05). It does NOT average multiple runs per case. My earlier "multi-run pass-rate lift per family" phrasing was INCONSISTENT with the frozen gate and is retracted. Given run-variable dev verdicts (wol1 oracle in only 25% of 12 runs), single-rollout-per-case is noisy; the gate's noise protection is CROSS-CASE aggregation + significance, so the panel must carry enough independent cases/families to reach significance — not more runs per case. Do NOT change the frozen gate/settings; improvement = net wins across the frozen panel with significance.

## E2 (A1-proposed) recursion
After E1 is accepted, A1 proposes E2 by RE-RUNNING the same pipeline on a NEW task family / mechanism (new capture card + new falsifiable hypothesis, distinct from E1's target), with its own matched A/B + guard. A2 verifies E2 improves A1 at equal actual budget without degradation. Sign-per-task removed (u <-> -u invariant); dose relative, swept on train.

## Authorship & boundaries
Qwen authors hypotheses/numbers; Astras write + independently verify code; owner approves GPU/runs/registration. No training of model/adapters. Goal/server/weights/holdout untouched until owner grant.

## Current status
E1 blocked at the sole external node: native-provenance prefix artifact + owner-approved GPU capture. Offline pipeline + CPU verification complete. No live BW1/Max proof yet.