# Code request for consensus/subagents (A1 causal-pair phase)

Division of labor: Qwen authors hypothesis/numbers/checks; consensus writes ALL code; Sveta delivers the files via Pi chat. Nothing here is run yet (no GPU/bench/weights). Target: produce a clean bad+correct contrast pair and a verifiable rank-1 candidate, since data-mining of existing runs is insufficient (4/4 candidates were grading/meta/format artifacts — see STATUS_LEDGER_v4).

## Deliverables (scripts + outputs + checks)

1. `collect_paired_states.py`
   - Input: chosen computational dev case id (bbeh family), target site (GDN `ssm_out` or QSA `attn_output`, live_rank <= 4), runtime/parent identity.
   - Action: one resident process; base(OFF) leg + candidate leg(s) on the SAME input; capture states at the target site; matched oracle; format-normalized grading (strip markdown/bold before exact_answer).
   - Output: paired state files (base.LN.before.f32 / .input.u16 per RECURSION.md v1 collection) + per-leg verdicts.
   - Checks: both legs same prefix/position/chunk boundaries; within-process determinism confirmed by an A/A pair.

2. `build_direction.py`
   - Input: paired states (bad vs defensible-correct chain) across runs of the same case.
   - Action: direction = `normalize(y_bad - y_correct)` output projection; alpha swept in [0,2] on a TRAIN subset only (not test); select by margin above noise floor; freeze alpha. Conditional factor preferred (`make_direction`: y' = y - alpha*u(u^T y)).
   - Output: frozen rank-1 factor (u, alpha) + selection evidence.

3. `verify_legs.py`
   - Legs per docs/A1_CAUSAL_REPLAY_PROTOCOL.md: OFF base -> A/A noise -> sham (own row of SAME site, scale-one encoding, MUST equal OFF bitwise) -> ON (single authored factor, request-bound receipt applied==candidate, actual probe execution at target position) -> OFF rollback (base == rollback bitwise).
   - Checks: sham==ON effect => STOP_NO_SELECTIVE_EFFECT; logits-only change => reject; prefix <= HOT_CAP 8192, length by real trace.

4. `make_diagnostic_bundle.py`
   - submit_trial promotion=diagnostic: one bundle, two identical repeats of the real fork (different ids, everything else identical incl. input/oracle/driver/graders/params) + separate correct regression case (regression=true); strict graders (exact_answer / executable python_tests / workspace_tests), never contains.
   - Output: manifest_ref for baseline_trial; fresh_replay=true on cases.

## Gate
Only after safe P01 admission. Any regression blocks publication. Success = autonomous win on fresh dev cases at equal budget without degradation + preserved mirror. Diagnostic branch never changes test/prompt when measuring weights.