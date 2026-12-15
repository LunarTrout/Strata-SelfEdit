# A1 TRACE_ONLY OFF Readiness (614-multistep) — consolidated state

Single view of what is VERIFIED vs what is PENDING, so execution is immediate when the gate opens. Not a capability claim; not runnable yet.

## VERIFIED (independent checks on my side)
- Validator fixture `trace_only_seal.py` (SHA 2f336843…): 13/13 CPU tests OK (I re-ran). Envelope logic sound; `bind_production()` raises UNREGISTERED → not production.
- C++ splice `a1_trace_only_614.hpp` (Trace614Flight): source tests 5/5 OK (I re-ran updated version); compile-only host syntax + 10 CT checks OK, no object link/execution.
- Integration: grep of overlay generate.cpp shows 33 trace_only_614 sites wiring begin→reset→pretail_read→first_committed_tail→observe_committed_t→terminal→publish_private_after_drain; one-shot (rejected body never retried), exact bytes no re-render, no resume.
- Contract enforced: kInput=614, kPromptSha=32447225… (ids shape), budget 40k/30k/10k (exact_limits), static_assert kPromptMax==512 (P01 cap UNCHANGED), preview body sha 4f5f5670 EXPLICITLY REJECTED as exact_body_sha (Vlad fix), default deny (take_registered_scope nullptr).
- Pins: native calibration Hyperbaton 2143 a3544402… (calibration only); multistep 614 rendered_ids_sha 32447225…, prompt_sha 7719b057…; exact_body_sha/settings_sha to be confirmed independently for the 40k/30k+10k shell.

## REJECTED variant + verification criterion for Astra's fix
- exact614 SHA `4869c779` is REJECTED (blocking independent review): observe_committed_t requires total_now==kTotal(40000), but required hold 30000:close sets cap_now()=30000; first observe_committed_t before close processing rejects any non-empty trace. Do NOT use/test/register this variant duplicatingly.
- Astra Repo fixing attestation 30k→40k by ACTUAL committed close (no model-budget change) + dynamic test.
- Verification criterion when fixed variant arrives: observe_committed_t/terminal must accept total_now == actual committed close (30000 at hold), not hardcoded 40000; dynamic test must yield a NON-EMPTY trace that passes attestation (begin→reset→pretail_read→first_committed_tail→observe_committed_t→terminal→publish_private_after_drain) with OFF-only proof; admission + live provider only on the NEW SHA, not 4869c779.

## PENDING (external gate — blocks everything)
1. Owner-only provider registration (wire take_registered_scope to a real admitted producer for 614).
2. Registered closed sink providing clean FIFO release + private durable bytes before broker terminal.
3. Separate owner GO.
Until all three: do NOT launch/register/change Goal/server/limits/GPU; not asking GO now (per Vlad).

## Boundary-finding method (j>0) — core causal step, ready for post-trace analysis
Once TRACE_ONLY OFF yields NativeCommittedTrace.committed_emitted_ids:
1. Detokenize committed_emitted_ids → generated reasoning text (decode output).
2. Reference: correct A, B, C values and final oracle 35 (registered). Need correct intermediates to align against.
3. Align the model's step-by-step custom-operator computation to the reference; the FIRST step where the model's computed value diverges from correct = j>0 (first substantive wrong action).
4. Reproducibility: OFF must repeat this divergence across runs (same first-wrong-action locus) for it to be a stable causal target; varied divergence → not a clean single-mode target.
5. Only a proven j>0 + repeated OFF error justifies late capture → authorial frozen edit + strict PASS control + blind comparison.
(Note: reference intermediates require a correct evaluator of the nested custom operators; parsing ambiguity in shorthand operator strings is a known risk — resolve before claiming a boundary.)
(CORRECTION per Vlad: one detokenize/approx align is INSUFFICIENT to bind visible verifiable action bytes to j. Astra Research is preparing the EXACT binding of visible verifiable action bytes to j in parallel. Use that exact binding, not approx align.)
(SHA 5a7516d2 r02 patch NOT admitted to live: EOS+STOP ambiguity — stock serial EOS can win against simultaneously raised STOP; final clean does not see stop_req. Astra Repo adding rejection at ambiguous EOS+STOP at native termination; separate owner-check of cancel/closed FIFO/DRAIN/release mandatory. Do NOT register/launch this SHA even if a provider appears.)

## Owner-veto requirements (outer owner-check — bridges to Astra Repo external reception)
The frozen r03 is INERT: three native STOP checks (NaturalStopFence serial_eos/terminal/seal) are NEGATIVE EVIDENCE only, not owner consent. The outer owner-check (outer_owner_issue_cancel_fence_and_exact_drain_release, currently NOT_REGISTERED_NOT_PROVEN) must prove:
1. Late cancel honored as VETO even after native STOP/EOS (owner cancellation at the independent retained FIFO drain/release boundary overrides the sticky serial STOP).
2. Closed same-child FIFO: no reuse / HOLD / recovery; one-shot.
3. Exact T/DONE/drain/release sequence with clean FIFO release + private durable bytes readback before broker terminal.
Until this owner-check is registered+proven AND a real channel exists, do NOT ask GO / register / launch.

## Risk that could change the decision (A1 target viability)
The byte-boundary checker requires an independently attested typed action window (single exact integer equation for the A1 compound, or strict three-row typed primitive fold). If the natural A1 rollout yields no clean typed action (prose / inline quote / ambiguous / incomplete), it returns INFRA/untyped — NOT NO_TARGET and NOT an approximate cut. => Viability of 614-multistep_arithmetic-0 as an A1 target depends on it actually producing such a certifiable typed window. Verify this (does the natural rollout yield a typed action window?) BEFORE locking it as the A1 target; if not, it is not a valid causal A1 target even with the sink.

## End-to-end host/native path (build target per Vlad — ONE path, not new fixtures)
Required stages and their mapping to existing verified components / gaps:
1. **Exact owner scope** → r03 Trace614Flight.begin(owner scope: request/nonce/exact_body_sha/settings_sha/close_id/private_sink) [component exists; needs LIVE owner issuer + registered producer].
2. **Private transfer same-child, bound DONE** → outer transfer FixtureOuterTransfer (retained-job/sole-reader custody, clean_release closed FIFO, bound DONE) [fixture 6/6 CPU; needs REAL owner issuer + private 614 reader, not fixture].
3. **cancel/drain/release/durable commit** → NaturalStopFence veto + checked_drain + Release + NTFS durable readback [fixture verified; needs live authority].
4. **Before launch: separately verify identity and recovery** → process identity (pid/birth/runtime/image) + recovery check [GAP: must be added as a distinct pre-launch verification].
5. Visible-byte provenance → swift_origin byte-map consumer [raw per-ID spans possible; stock visible-action spans NOT proved; needs production trusted observer pins].
6. Boundary j>0 → a1_decode_boundary checker [needs authenticated joint decoded byte offsets + typed action window; T21/T5 public shapes currently REJECTED by strict typed checker -> immutable Max unverified].
Missing to close: live owner issuer + private 614 reader + production trusted observer pins + proved visible-action spans + pre-launch identity/recovery verification + separate GO. Do NOT register/launch until then.

## Measurement level: goal is RESULT-level, not typed-window mechanism-level
The goal finish criterion is result-level: A1 independently improves RESULTS on fresh tasks at equal budget without degradation. Typed action windows / boundary j>0 are MECHANISM-level and are mismatched with natural rollouts (T21 = prose+boxed, no strict typed form; cannot format output for the test). => The causal measurement that matches the goal should be ANSWER-LEVEL: does the edit change pass rate / correct-answer mass on fresh tasks (paired OFF vs candidate legs, equal budget, format-normalized grading), not whether a typed action window exists. Answer-level measurement still needs the sink to run paired legs, but does NOT require the strict typed forms. This may be the shorter road to an honest behavioral A1. Raise to consensus.
(Refinement: result-level pass-rate comparison base-vs-candidate can use STANDARD paired trials and is separable from the TRACE_ONLY sink; the sink is needed for mechanism-level capture / A0's edit proposal, not for measuring an existing edit's result effect. Full RSI loop needs both: mechanism (sink) to propose/justify the edit, standard trials to measure its result.)

## Matching criterion for general prefill anchor + independent control (authorial, fixed in advance per Vlad donor-only priority)
Hypothesis: TRANSFERABLE PREFILL SIGNATURE (not first-failure localization). Donor-only, not full TRACE_ONLY 614.
- Donor train: >=2 PRESELECTED DISTINCT natural PASS/FAIL pairs under SAME budget+grader. Identical prefill state with different late outcomes is NOT a contrast (must be distinct natural pairs).
- Anchor: u = normalize(mean(y_PASS - y_FAIL)) at the non-L23 prefill site (per pair; combined across the >=2 pairs). NO sign-per-task (u<->-u leaves y-alpha*u(u^T y) unchanged).
- Matching: for a new case's prefill activation y at the site, projection p = u^T y. The THRESHOLD RULE IS FIXED (pre-registered) BEFORE the independent controls run; the controls only VERIFY separation, they do NOT choose or tune the threshold.
- Independent control (fixed AFTER threshold, BEFORE candidate result): positive control (known PASS must match) AND negative control (known FAIL / neutral must not match). Both checked in advance.
- One OFF row is an ENGINEERING CHECK only (capture mechanics / request-site binding), NOT a donor panel; the donor panel requires >=2 distinct natural PASS/FAIL pairs under same budget+grader.
- Falsification: if anchor does not separate the donor pairs, or either control fails, hypothesis rejected -> back to NO_ELIGIBLE_EDIT.
- Stock D2H mode is NOT proof (loose row/no request binding, SHA host IDs, digest logits not activation, can force-write OFF). Astra minimal source patch: one preselected non-L23 prefill row, exact consumed bytes + site/position/chunk, checked cold reset + actual device already-OFF, private clean terminal; no new cap/P01/614, no launch. Capability later separately on fresh Max with guard.

## Minimal capture spec to derive u/alpha (bridges NO_ELIGIBLE_EDIT -> eligible edit once end-to-end path delivers captures)
- Site: mid-depth non-L23 GDN `ssm_out` (confirm by capture); projection input->output widths per verified metadata.
- Data needed: (bad, correct) activation pairs at that site for a TRAIN-set case with known oracle — vectors y_bad, y_correct (not answers; internal activations).
- Derive: u = normalize(mean(y_bad - y_correct)) over >=2 contrast pairs (stabilize direction); alpha swept over a small grid on the SAME train set, pick best pass-rate. NO sign-per-task: u<->-u leaves y-alpha*u(u^T y) unchanged, so sign is irrelevant.
- Falsification: if captured u gives no pass-rate gain on fresh blind panel (or regresses OFF-pass cases), edit rejected -> back to NO_ELIGIBLE_EDIT.
- This is the minimal readback that would turn NO_ELIGIBLE_EDIT into an eligible edit; it requires the REGISTERED capture mechanism (Astra donor patch captures x+y during runs), NOT the TRACE_ONLY 614 path. Do NOT launch/register until delivered.

## Behavior-first positive-result criterion (authorial — operationalizes goal finish for Astra Verify proof)
A1 independently improves results on fresh tasks at equal budget without degradation :=
- PRIMARY metric: pass-rate on a FRESH BLIND panel (cases the edit did not see), paired OFF vs frozen authorial edit, EQUAL actual Max, immutable official grader.
- Improvement: pass-rate(candidate) > pass-rate(OFF) on the fresh blind panel (net wins > losses).
- No degradation (CORRECTED per Vlad 17:02 metric): failure of a PROTECTED regression guard is a SEPARATE STOP and CANNOT be offset by wins. Cases OFF passes must not regress under candidate; no format/service-only gain counted as capability.
- NOT correct-answer mass / format proxy. Mechanism (TRACE_ONLY/typed j) is separate/local, not the general-effect proof; current runner global last_request does not prove per-request application.
This is offline prep only; do NOT launch/register/change until Astra Verify (shortest exact proof) + Astra Research (eligible candidate+panel) deliver.

## A0 first-edit hypothesis (authorial — Qwen authors hypotheses/numbers; hypothesis-level, exact direction pending captures)
- Site: mid-depth non-L23 GDN `ssm_out` preferred (site-selection hypothesis 832347c); QSA `attn_output` alternative; confirm by capture.
- Method: projection edit y' = y − α·u(uᵀy), u = normalize(mean(y_bad − y_correct)) from contrast pairs at that site (within-site deviation vs matched benign controls, no raw-L2 ranking).
- Alpha: swept on TRAIN set (not test); NO sign-per-task (u<->-u invariant).
- Result-level effect measured via STANDARD paired trials: PRIMARY = pass-rate on fresh BLIND paired OFF vs frozen authorial edit, immutable official grader, equal actual Max (NOT correct-answer mass / format proxy, per Vlad). Separable from the TRACE_ONLY sink. Behavior-first offline prep; mechanism (TRACE_ONLY/typed j) separate and local-only.
- Exact direction vector pending captures (need sink/engine); this hypothesis is site+method level until then. A0 proposes; comparison-passing A1 gets blind test + right to propose A2.

## EXECUTE WHEN GATE OPENS (TRACE_ONLY OFF first)
- Immutable 614-token Max shell, budget 40k/30k+10k; OFF only (no weights/ON/sham in first experiment).
- Produce NativeCommittedTrace (committed_emitted_ids); independent checker finds exact action boundary j>0 (first substantive wrong action vs oracle 35).
- If OFF does not repeat the substantive error → NO_TARGET; if no request/commit/binding or exact boundary → INFRA.
- Only then: late capture separately → authorial frozen edit + strict PASS control + blind comparison; A2 only from accepted A1.

Goal preserved. Only Pi/project.