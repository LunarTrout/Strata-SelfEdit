# Proposal: answer-format canonicalization family (authorial short plan)

One new family hypothesis on a DIFFERENT mechanism than COMMIT/ABORT (state-version selection),
SettleBand (band balance), Hyperbaton/GlobalOrder (order realizability). Authorial plan only: not a
runner, not a run, not a fit. No goal/server/weight change. Marked DONE so this branch is not repeated.

## Hypothesis

On short list-answer items the failure mode is EXTRACTION/SERIALIZATION, not reasoning: the model
computes the correct content internally but emits a non-canonical surface form (wrong order /
delimiter / casing), so the strict grader marks it wrong despite correct content. A reversible rank-1
output-projection edit at L23 qsa can bias final-answer serialization toward the canonical form
without altering the reasoning trace.

## First observable action

The FIRST token of the final answer list after reasoning ends (e.g., first element of the
comma-separated answer). The error is observable as a mismatch between emitted surface form and the
canonical target while the reasoning content is correct.

## Close paired control

- Within-process A/A OFF legs on the same item: confirm the format error is STABLE within one process
  (not inter-request noise; engine is non-deterministic between requests, ca4661f).
- Sham = own row of the same site must equal OFF bitwise (no effect).
- Opposite control: an item where base already emits the canonical form must PASS (edit not needed
  there) — confirms selectivity, not a global format shift.

## Immediate-stop rule on PASS

If base Max emits the canonical form correctly (PASS) on the tied item, STOP immediately: no target,
no edit, no weight search. Also STOP_NO_TARGET if A/A legs diverge (error not stable within-process).

## Source / falsification

- Source (concrete historical artifact, NOT from closed list, NOT hidden): word_sorting-1 trial —
  emitted `<yes, no, no>` vs target `no, yes, no` (order/delimiter mismatch with correct content).
- Falsification: reject if (a) A/A legs diverge (unstable), (b) edit changes only logits without
  changing extraction, (c) sham gives the same effect, or (d) opposite control fails to PASS. Any of
  these => infrastructure/no selective effect, not a capability result.

## Scope

Authorial short plan; no GPU run, no fit, no leader/weight/server change, no holdout. Tied to current
trunk 8443EBA8... / runtime 4c932ecb only as binding context; activation gated on owner admission +
native diagnostics like the other branches.

DONE — branch formulated; do not repeat this proposal.