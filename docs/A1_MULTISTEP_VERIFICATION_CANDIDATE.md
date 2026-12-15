# A0-proposed edit: stabilize per-step nested-op computation (research-branch candidate)

Status: CANDIDATE SPEC for Astras — not run, no GPU/bench/weights applied. Grounded in existing dev results only.

## Hypothesis
The model's nested custom-operator arithmetic is **unstable run-to-run** (lacks stable per-step self-verification along the chain). A reversible weight-space edit at a computation-governing layer site can bias the residual stream toward consistent per-step evaluation, improving the chance of the correct final value on fresh cases at equal budget.

## Grounding (existing dev, no new tasks invented)
- Anchor: `multistep_arithmetic-0` from `trials/manifests/stable-fail-three.json` (source `bench/bbeh23.json`, BIG-Bench Extra Hard, arXiv 2502.19187v2; oracle **35**; reasoning_effort off; walls above observed spend => failures are not truncation artefacts).
- Bad branches (finish=stop, wrong): `21d17c46` -> A=0, B=-9, C=6, final **-15**; `5cc360ed` -> A=20, B=3, C=6, final **17**. Most other runs truncate @2048/4096.
- A and B diverge across runs (C=6 in both) => computation unstable, not a single fixed slip. This is the motivating fact.

## Proposed edit (A0 authors place/direction/numbers)
- Place: a **non-L23** site governing step-wise computation — a GDN `ssm_out` or QSA `attn_output` projection (live_rank <= 4; exact live slots re-checked per runtime via engine_info/layer_scan). L23 doses are closed; do not reuse them.
- Direction: `normalize(y_bad - y_correct)` output projection built from **contrast pairs across runs** of the same case (paired states), not a single trace. Conditional factor preferred: `make_direction` gives `y' = y - alpha*u(u^T y)` (projection multiplier 1-alpha); replacing u by -u changes nothing; alpha in [0,2].
- Numbers: alpha swept on a train subset only (not test); pick by paired-leg margin above noise floor, then freeze.

## Verification protocol (per docs/A1_CAUSAL_REPLAY_PROTOCOL.md)
Legs in one resident process, state reset each time: OFF base -> A/A noise (within-process determinism only; engine is non-deterministic between requests) -> sham (own row of SAME site, scale-one encoding, must equal OFF bitwise) -> ON (single authored rank-1 factor, request-bound applied==candidate receipt, actual probe execution at target position) -> OFF rollback (base == rollback bitwise). Prefix <= HOT_CAP 8192, length by real trace.

## Success measure
Autonomous win on **fresh** dev cases at equal budget without degradation: strict graders (exact_answer / executable python_tests / workspace_tests), mirror/preserved correct behaviour kept. Two real wins on the same fork + saved control + no regressions before any promotion claim.

## Negative control / FAIL boundary
- sham == ON effect => no selective effect => STOP_NO_SELECTIVE_EFFECT.
- Effect only in logits, or breaks mirror as a constant strategy => reject.
- Any regression blocks publication. Diagnostic branch never changes test/prompt when measuring weights.

## Blocked fact (not forced)
Exact first divergent operator requires reliable correct recomputation of A/B/C intermediates; the chained-op notation is ambiguous (`4 *-- -5 = (4*-5) -- -5` conflicts with the two-op rule), so a wrong "correct" value would be worse than none. Candidate therefore stays at layer-site granularity, not arithmetic-step granularity.

## Next for Astras (only after safe admission)
1. `paired_states.py discover` / collect paired states across runs of `multistep_arithmetic-0` (bad vs defensible-correct chain) on the current runtime/parent.
2. `state_screen.py` filter (>=2 usable layers, leave-one-out tasks); do not weaken on zero.
3. `build_projection_program` per tensor + `pack_factored_adapter(parent=current leader)`; check dimension + total rank per slot.
4. `submit_trial` promotion=diagnostic (one bundle, two identical repeats of the real fork + separate correct regression case), then fresh originals + control at equal Max budget.