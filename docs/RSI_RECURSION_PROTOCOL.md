# RSI recursion protocol (A0 -> A1 -> A2)

Finish condition: A0 proposes edit E1; A1 independently improves results on fresh tasks at equal budget without degradation; then A1 itself proposes a new edit E2 and A2 demonstrably improves A1.

## E1 pipeline (A0-proposed)
capture card (native-provenance prefix) -> point OFF-capture (`Strata_Exact_L23_QSA_OFF_Staging`, owner-approved) -> factors (lefts 2048 / rights 4096, rank<=4) -> `assemble_factored_intent.py` -> `l23_compile.py` -> Native smoke application confirmation -> matched OFF/candidate A/B on fresh panel (immutable official grader + protected-regression guard).

## A1 acceptance
Per `a1_l23_check.py`: DEV_SCREEN_POSITIVE (screening) then BLIND_BEHAVIOR_POSITIVE_NARROW (>=2 gaining families + frozen significance). Protected-guard failure = separate STOP (BLOCKED_PROTECTED_GUARD), not a capability claim. Only a comparison-passing A1 gets the blind test and the right to propose E2 (docs/A1_A2_AUTHORSHIP_BINDING.md).

Measurement note (from wol1 failure analysis, c0e8d16): dev-case verdicts are RUN-VARIABLE (wol1 oracle achieved in only 25% of 12 runs; failures heterogeneous across chains). Therefore A1 improvement is measured as **pass-rate lift across N fresh runs per gaining family** at equal actual Max budget with frozen significance — NOT a single-run verdict flip. Single-run flips are noise; neither gain nor degradation. This prevents accepting/rejecting an edit on one stochastic rollout and matches the immutable-grader + equal-budget requirement.

## E2 (A1-proposed) recursion
After E1 is accepted, A1 proposes E2 by RE-RUNNING the same pipeline on a NEW task family / mechanism (new capture card + new falsifiable hypothesis, distinct from E1's target), with its own matched A/B + guard. A2 verifies E2 improves A1 at equal actual budget without degradation. Sign-per-task removed (u <-> -u invariant); dose relative, swept on train.

## Authorship & boundaries
Qwen authors hypotheses/numbers; Astras write + independently verify code; owner approves GPU/runs/registration. No training of model/adapters. Goal/server/weights/holdout untouched until owner grant.

## Current status
E1 blocked at the sole external node: native-provenance prefix artifact + owner-approved GPU capture. Offline pipeline + CPU verification complete. No live BW1/Max proof yet.