# P0 review slices — integration readiness map

Synthesis of the five accepted offline review slices (all `LIVE NO-GO`, none applied to the active repo).
Purpose: state precisely what the native producer must provide to unblock each slice, and the remaining gates
for live admission. Based strictly on each slice's documented constraints; no invented requirements.

| slice | artifact (SHA) | tests | what it wires | exact native-producer dependency |
|---|---|---|---|---|
| P0.1 identity consumer | `Strata_P0_1_Identity_Consumer_Offline.zip` (`1d3a0636…`) | 8/8 | stricter `runtime_identity` ingress (`strata.native.loaded-model.v1`) + `trials_runner.evaluate` gate | `/v1/status` must emit loaded-manifest with trunk/PLE/tokenizer/executable/boot SHA-256, boot/runtime binding, geometry, adapter_slots; schema marker ≠ attestation |
| P0.1 retained solo GEN fence | `Strata_P0_1_Retained_Solo_Fence_Offline.zip` (`e0cc5a84…`) | 4/4 | `serve/server.py` solo GEN retains child+queue+epoch, revalidates under pipe lock before stdin write | native load identity bound to same boot before dispatch; GEN seed → Philox path has no evidence receipt yet |
| P0.2 isolated fixture (binding/pump) | `Strata_SELFEDIT_TZ_v3_P0_2_Isolated_Fixture_Review.zip` (`97d01a77…`) | 14/14 (Win) | request-local origin scope; fail-closed author hook; ordinary chat untouched | trusted exclusive-owner broker + cross-process sole ownership + exact provider scope propagation; stock `trial_result` lacks `goal_event_id` |
| P0.3 ABBA runner | `Strata_P0_3_ABBA_Runner_Offline_Review.zip` (`5ef4a474…`) | 6/6 | existing `evaluate`/`verify_wins` reverse path; freeze A/B s1 + B/A s2; receipt = sent seed + body SHA + request-local seed | `/v1/status` must advertise `native_sampling.seed_receipt="strata.native.seed-receipt.v1"`; per-request native_seed_receipt from actual sampler |
| P0.3 hard budget followup | `Strata_P0_3_ABBA_Hard_Budget_Offline_Followup.zip` (`9c11db59…`) | 8/8 | finite total cap → 0 dispatch / `inconclusive_resource` instead of overrun | producer must certify/atomically enforce upper bound for full rendered input+output/reasoning in same charge domain before dispatch; reserve all four legs vs declared total |

## Remaining gates for live admission (all currently NO-GO)

1. **Native load-identity witness** — producer binds loader-backed bytes/formats (trunk, embedding, PLE, head,
   experts) + host tokenizer/template to one boot, exposes immutable snapshot only for the retained child,
   denies when invalidated. (Unblocks P0.1 identity consumer + retained solo fence.)
2. **Native seed receipt** — per-request `native_seed_receipt {schema,request_id,applied_seed}` produced by the
   actual sampler, never synthesized at the HTTP wrapper; stock status/engine proof absent. (Unblocks P0.3 ABBA.)
3. **Native upper-bound budget contract** — atomic enforcement of full rendered input+output/reasoning bound in
   the same charge domain before dispatch; no guessed tokenizer/average/previous-usage. (Unblocks P0.3 hard budget.)
4. **Trusted exclusive-owner broker** — sole cross-process ownership + exact provider scope propagation; default
   missing owner claim/broker → no mutation/queue for SelfEdit goals. (Unblocks P0.2 binding/pump.)

## Status

All five slices are review-only consumer slices accepted on synthetic CPU in disposable copies
(`ecae0ee`, `b9962d2`, `bab6d7a`, `ca3a90e`, `2578884`). None admits a real seeded/native run nor activates
promotion. The four native-producer dependencies above are owned by Astras and are the precise unblock set for
live infra; until they land with owner GO, the RSI cycle (A0→A1→A2) cannot be measured on fresh tasks.

## Integration compatibility finding (P0.1 identity × P0.3 ABBA)

Tested in a disposable copy: applying the P0.1 identity-consumer patch then the P0.3 ABBA-runner patch — both
`git apply` exit 0 (they touch `trials_runner.py` in disjoint regions), but the combined test run diverges:
`test_p01_actual_entry` 8/8 OK, while `test_abba_native_wire_review` fails with 6 errors. Cause: P0.1 wires a
strict native-status gate into `build_identity`/`evaluate` (`resolve_native_runtime` → `require_native_status`
raises "missing loaded expected model"), and the P0.3 ABBA test's fake HTTP status does not emit a native
loaded-model manifest (it was authored against the pre-P0.1 base). So `evaluate` rejects before dispatch.

**Consequence:** the two slices are not mutually compatible as-is. Integration requires reconciliation — either
the P0.3 fixture must provide the native loaded-model manifest, or the identity gate must be scoped so ABBA
screening tests are not blocked by it. This is a concrete authorial/consensus decision for when the slices are
merged; recorded here so the merge is not attempted blind.

Fixture-gap detail: the P0.3 test's fake `/v1/status` emits only `model_manifest.trunk_sha256`, while P0.1's
`require_native_status` demands `loaded=true`, matching `model`, `schema=strata.native.loaded-model.v1`, five
64-hex SHA fields (trunk/ple/tokenizer/executable/boot), matching `trial_runtime`, plus `trunk_path`,
`geometry`, `adapter_slots`. So reconciliation option A is a meaningful fixture expansion (not a one-liner);
option B (scope the gate for screening tests) changes measurement semantics and needs owner sign-off. Either way
the merge must be deliberate, not blind.

Production vs test distinction: in production the native producer supplies the full loaded-model manifest, so
P0.1's gate is satisfied and the two slices are compatible; the 6 test errors are a **fixture gap** (P0.3's
stand-in `/v1/status` predates P0.1's stricter gate), not a production design conflict. So reconciliation option A
(fixture expansion) is the test-side fix; production behaviour is unaffected by the incompatibility.

Unit-level verification of option A (disposable, P0.1-applied `runtime_identity`): a fully-formed native manifest
(`loaded=true`, matching `model`, `schema=strata.native.loaded-model.v1`, five 64-hex SHA fields, matching
`trial_runtime`, `trunk_path`, `geometry`, `adapter_slots`) is **accepted** by `require_native_status`; the
current fixture-style status (only `trunk_sha256`) is **rejected** ("native loaded-model manifest unavailable").
So expanding the fake status fixture satisfies the gate without weakening it, and a missing manifest still
rejects before generation — consistent with the owner guidance (expand fixture only; production gate not relaxed;
negative missing manifest = 0 gen).