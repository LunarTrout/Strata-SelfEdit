# A1 dev-target TZ: COMMIT/ABORT symmetric state-version pairs

Authorial choice (Qwen, version b79c5d0, Fixed runtime 4c932ecb). Derived from Astra night route
(ASTRA_NIGHT_RSI_ROUTE_20261215.md). Old cases NOT replayed (SettleBand 3/3 PASS, GlobalOrder
EXPLORATORY_PASS, band-36a-k30 non-reproducible — all closed).

## Why this target differs from SettleBand (verified in tools/gen_band_scan.py)

- SettleBand: partner-swap permutation, band-length balance near budget wall, correct letter fixed
  at D; failure mode = base runs out of allowance -> coin-flip letter. Not a state-selection error.
- COMMIT/ABORT family: two explicit state versions (committed, tentative); one final operation on a
  symmetric branch. Oracle = transition table: after COMMIT state == tentative; after ABORT state ==
  previous committed. Both values differ. Failure mode = "applied wrong snapshot" at the final action.
  Structurally different task (state-version selection vs permutation), so not a SettleBand repeat.

## First observed wrong operation + negative control

- Wrong operation: at the final action the model derives the wrong state version — e.g. after COMMIT
  it emits the previous committed value instead of tentative, or after ABORT it keeps tentative
  instead of reverting to previous committed. Type: applied-wrong-snapshot.
- Negative control (mirror): the opposite branch must be solved correctly by base; and sham (own row
  of the same site) must NOT fix the error. An edit toward "always choose last" or "always choose old"
  is required to break exactly one branch — that breakage is the selective-effect signature.

## Short TZ for Astra's ready checker (CPU part only now; GPU slot/admission = owner)

1. CPU oracle: transition table producing two admissible final states + divergence type.
2. Host pre-fixes 2 pairs of cases (4 OFF max), different names/formulations and initial states and
   variant positions; vary the key operation, never the answer in a hint.
3. Separate code-level fixture asserts both admissible final states manually on demo data.
4. Freeze SHA of template, simulator, composition, rules, caps BEFORE any run.
5. Reserve a separate author-invisible family/renderer (independent formulations) for full eval;
   renaming the same dev lines is NOT blind confirmation.
6. State check + extraction method fixed before run; marking does not change historical strict grader.

## Screen + causal protocol (after admission + working native diagnostics)

- Screen: one pre-limited OFF/Max over 4 short fresh cases; no lowered thinking, no driving to token
  cap. Need >=2 distinct base errors of ONE branch with same wrong-action type AND opposite branch
  correctly solved. Else STOP_NO_TARGET. Do not pick a fifth case after viewing.
- Causal replay: two OFF legs (noise), sham = own row of same site, one substitution, rollback, one
  resident process; state reset to identical raw token prefix + parent + position/chunk each time.
  Save native token IDs up to first wrong decision (no re-tokenization). Diagnostic cut BEFORE
  serialization of the first wrong state version (not first token boundary, not final letter).
  Require actual executions at the right place and sham/rollback == OFF bitwise; violation = infra.

## Stop criteria (authorial)

- INFRA_CAPTURE_BLOCKED: diagnostic no-op does not show execution at chosen site with rollback to
  original state.
- STOP_NO_TARGET: screen yields <2 distinct same-type errors on one branch, or opposite branch not
  correctly solved.
- STOP_NO_SELECTIVE_EFFECT: candidate gains only by margin, or sham gives same gain, or edit breaks
  the mirror branch.
- STOP_RULE_NOT_COMPILABLE_FROM_EVIDENCE (WeightCode second move, only if no natural recurrence):
  explicit common state rule + matched positive control (base Max + one common hint performs action
  more reliably than base Max without it); if rule does not change action or does not transfer after
  removing hint on selective exact-prefix patch, stop; no dose scan, no gate change.

## Counterexample check + alternative mechanism

- No counterexample to the family's validity asserted: design requires both state values differ and
  checks both branches, so a bias-edit must break one branch. The only "no-target" outcome is the
  model ignoring the committed/tentative distinction (both branches fail equally) -> STOP_NO_TARGET,
  which is an honest stop, not a reason to open holdout or run a big search.
- Alternative mechanism if COMMIT/ABORT yields no target: WeightCode second move above (causally
  verifiable application of an explicit rule, not a promise of new ability).

No GPU experiments, weight changes, hidden runner, or restarts at this step.