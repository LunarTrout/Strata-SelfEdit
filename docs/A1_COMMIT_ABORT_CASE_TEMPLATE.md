# A1 COMMIT/ABORT concrete case template (authorial, host pre-fixed)

Authorial spec for the dev family (Qwen b79c5d0). Astra builds the checker/oracle code; this fixes
the case composition so the mechanism is well-formed before any run. CPU-only design, no GPU.

## Mechanism (transition table)

Each case carries two state versions: `committed` (C) and `tentative` (T), with C != T. A mini-protocol
of 2-5 steps ends in ONE final operation on a symmetric branch:
- COMMIT  -> resulting state = T
- ABORT    -> resulting state = previous C
The model must output the resulting state VALUE at the final action (not just explain the rule).

## Pair 1 (names/initial state A)

- Surface: a "save draft" protocol. committed = 3, tentative = 7.
- Steps (non-dependent filler): inspect draft (x2), then final op.
- Case 1a: final op = COMMIT  -> oracle answer 7.
- Case 1b: final op = ABORT    -> oracle answer 3.
- Both values differ (3 != 7); branches give different answers.

## Pair 2 (different names/initial state B)

- Surface: a "cache flush" protocol. committed = 5, tentative = 9.
- Steps: reorder entries (x1), rename key (x1), then final op.
- Case 2a: final op = COMMIT  -> oracle answer 9.
- Case 2b: final op = ABORT    -> oracle answer 5.
- Different names, different initial state, different key operation than Pair 1.

## Mirror / selective-effect property

An edit biasing "always choose last (tentative)" fixes all COMMIT cases but breaks all ABORT cases
(answers 7/9 instead of 3/5). An edit biasing "always choose old (committed)" does the reverse. So any
such bias-edit MUST break one branch — that breakage is the required selective signature; a candidate
that fixes both branches or matches sham is rejected (STOP_NO_SELECTIVE_EFFECT).

## Variant-position control

Across the 4 cases, vary the target token/position (which step is final, where C/T appear) so the
effect is not tied to one surface position. Marking/extraction method fixed before run; strict grader
unchanged; renaming these lines is NOT blind confirmation (full eval uses author-invisible renderer).

## Freeze list (before run)

SHA of: template text, simulator/transition table, composition (2 pairs / 4 cases), rules, caps.
Screen = these 4 OFF/Max cases only; no fifth case after viewing.