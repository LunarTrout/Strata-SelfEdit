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

## Nearest counterexample / mirror

- Mirror: the opposite branch — after ABORT, emitting T is wrong; after COMMIT, emitting C is wrong.
  A correct selective edit must fix one branch and break the mirror (selectivity signature).
- Counterexample (excluded by design): an item where C == T would make both choices correct -> no
  wrong-first-choice signal; rejected because the family requires C != T.

## Rejection condition

Reject the criterion if: (a) the semantic parse is ambiguous (the answer maps to both C and T), so the
oracle cannot distinguish without format normalization; (b) A/A OFF legs diverge within-process (error
not stable); (c) sham (own row, same site) gives the same effect as ON; (d) the edit fixes both branches
or only changes logits without changing the committed state. Any of these => not a semantic capability
result (infrastructure / no selective effect).

## Scope

Authorial short plan; activation gated on owner admission + native diagnostics like other branches.
Priority goes to a confirmed P1/COMMIT-ABORT artifact when received. No GPU run, no fit, no leader/
weight/server change, no holdout.