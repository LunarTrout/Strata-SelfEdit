# Semantic criterion proposal: format-free first-choice correctness (authorial)

Distinct from f622ab1 (format-canonicalization = evaluator diagnostics, NOT ability improvement; not
repeated, no weight tuning to delimiter/order). This is a SEMANTIC check on current dev evidence: one
transferable rule where the oracle distinguishes a wrong first choice from a correct one even with
free format. Authorial plan only: no GPU/server/weight/holdout change until admission.

## Semantic criterion (transferable rule)

State-selection transition rule: each item carries committed (C) and tentative (T), C != T; the final
operation is COMMIT (result = T) or ABORT (result = previous C). The oracle evaluates the FINAL STATE
VALUE semantically, independent of surface form (order/delimiter/casing free). A WRONG FIRST CHOICE is
committing to the non-resulting state (e.g., emitting C after COMMIT); CORRECT is emitting the
resulting state. The rule transfers across items because it depends only on the transition table, not
on any particular rendering.

## Source (concrete current dev evidence)

COMMIT/ABORT plan ce2efe2a (cases P01/P02, expected values ZINC/BARK, first_visible_action READ).
Binding context: trunk 8443EBA8... / runtime 4c932ecb. Not from closed list (Hyperbaton/ladder/band/
SettleBand/GlobalOrder), not hidden.

## Mirror / selectivity (corrected)

- Target = the branch where base stably fails (e.g., COMMIT case emitting C instead of T). Mirror =
  the opposite branch (ABORT), which base solves correctly.
- The REAL edit must FIX the target AND PRESERVE the correct mirror. Breaking the mirror is obligatory
  ONLY for a negative constant strategy (e.g., an "always emit T" bias), which is NOT the real edit and
  is rejected as non-selective.
- Success on BOTH branches (target fixed + mirror preserved) is NOT reject — it is the desired effect,
  provided: OFF is stably target-wrong / mirror-right, sham does not save, ON gives target-correct /
  mirror-remains-correct.
- Counterexample (excluded by design): an item where C == T would make both choices correct -> no
  wrong-first-choice signal; rejected because the family requires C != T.

## Truth table (4 legs)

| leg      | target | mirror  | note                          |
|----------|--------|---------|-------------------------------|
| OFF      | wrong  | right   | baseline stable error         |
| sham     | wrong  | right   | == OFF bitwise, no effect     |
| ON       | correct| correct | real edit fixes target, keeps mirror |
| rollback | wrong  | right   | == OFF bitwise (reversibility)|

## Observed READ decision vs unproven hidden CoT failure

- OBSERVED: the first visible action is READ (ce2efe2a cases, READ=[A-Z]{4}); the evidenced error is at
  the final state-value emission (target wrong). This is what the oracle can check format-freely.
- UNPROVEN: we must NOT claim the FIRST failure lies in hidden CoT reasoning; only the observable
  READ/final decision is evidenced. Do not conflate the observed first wrong decision with an earlier
  unproven hidden-CoT failure.

## Rejection condition

Reject the criterion if: (a) the semantic parse is ambiguous (answer maps to both C and T), so the
oracle cannot distinguish without format normalization; (b) A/A OFF legs diverge within-process (error
not stably target-wrong/mirror-right); (c) sham saves (sham effect == ON); (d) ON fails to fix the
 target, or ON breaks the mirror in a way matching a negative constant strategy rather than preserving
it; (e) only logits change without changing the committed state. Frozen ce2efe2a and READ=[A-Z]{4} are
NOT changed by this correction; old runs are not re-evaluated.

## Scope

Authorial short plan; activation gated on owner admission + native diagnostics like other branches.
Priority goes to a confirmed P1/COMMIT-ABORT artifact when received. No GPU run, no fit, no leader/
weight/server change, no holdout.