# CPU acceptance: P0.1 identity-consumer + P0.3 ABBA-runner offline reviews

Two review-only consumer slices from Astras (decision 22:16). Disposable copies only; no live calls,
no engine/service changes, no Goal/weights/holdout/frozen-gate touched, no GPU.

## P0.1 Identity Consumer Offline

Artifact `Strata_P0_1_Identity_Consumer_Offline.zip`, 4438 B, SHA-256
`1D3A0636B8235D0B6AC9D8E27E0A6DCC1E0206A5D1FDD018437EC65A064B35F1` (verified). Base PR `f85bc6e`;
TZ SHA `91aa3fa4…`. Touches `runtime_identity.py` (+`require_native_status`, `resolve_native_runtime`),
`trials_runner.py`, adds `test_p01_actual_entry.py`.

| check | result |
|---|---|
| ZIP SHA-256 | PASS |
| `git apply --check` vs active repo | exit 0 PASS |
| `git apply` + `unittest test_p01_actual_entry` (disposable, full repo context) | **8/8 PASS** (matches README "8 PASS") |

Stricter native-status ingress contract (`strata.native.loaded-model.v1`, boot/runtime binding, trunk/PLE/
tokenizer/executable/boot SHA-256, geometry, adapter_slots). Review candidate, **not** drop-in reactivation:
today's real `/v1/status` is correctly rejected. Existing `test_evaluate_identity_gate` fixture needs migration.
Hard production blocker documented: `server.py` `Service.v1_status` (lines 5496–5542) emits model/loaded/
fingerprint/defaults, no loaded-manifest; schema marker ≠ cryptographic attestation.

## P0.3 ABBA Runner Offline Review

Artifact `Strata_P0_3_ABBA_Runner_Offline_Review.zip`, 9631 B, SHA-256
`5EF4A474911A9E62C41ACB8BAF124C489483B9B52152B70DA61CDEC27DD944D3` (verified). Base `79ea5e1`/`f85bc6e`
runner; TZ §P0.3 + §5.2. MANIFEST bad=0 (4 files). BASE pins: `deterministic_seeds.py` + `trial_environment.py`
MATCH; `trials_runner.py`/`research_gate.py` differ only by line-ending artifact (disk CRLF vs pinned LF blob) —
`git apply --check` exit 0 confirms the patch applies cleanly to the working tree.

| check | result |
|---|---|
| ZIP SHA-256 | PASS |
| MANIFEST.sha256 (4 files) | bad=0 PASS |
| `git apply --check` vs active repo | exit 0 PASS |
| `git apply` + `unittest test_abba_native_wire_review` (disposable) | **6/6 PASS** (matches TEST_RESULT.txt) |

Existing `evaluate`/`verify_wins` reverse path (not a second runner); freeze A/B s1 + B/A s2 from
manifest+case+replicate before dispatch; receipt stores sent seed + serializer body SHA + request-local seed;
reused/mismatched receipts rejected; no duplicate case IDs. Win-only reverse confirmation remains **screening**,
not full-panel ABBA, not capability. Strict offline proposal: `/v1/status` must advertise
`native_sampling.seed_receipt="strata.native.seed-receipt.v1"`; stock status proof absent → no seeded run admitted.

## Verdict

`P0_1_P0_3_OFFLINE_REVIEW_OK` — both slices apply cleanly and their tests pass in disposable copies
(P0.1 8/8, P0.3 6/6). Both are review-only consumer slices with **LIVE NO-GO**: native witness / seed receipt
absent in stock runtime, so neither admits a real seeded/native run nor activates promotion. Not drop-in
reactivation; existing fixtures need migration. P0.2 remains the earlier nonmutating offline review (`ecae0ee`).

## Owner confirmations (Vlad) + known issue

- SHAs confirmed by owner: P0.1 `1d3a0636…35f1` (base `f85bc6e`, 8 fake-HTTP tests, 6 rejections before
  generation; old status emits no load proof — do not forge manifest); P0.3 `5ef4a474…44d3` (base `79ea5e1`,
  6 fake-HTTP tests, four serialized bodies A(s1),B(s1),B(s2),A(s2); initial-win screening only).
- **P0.3 known issue (independent reviewer): token overrun — cap=19 yields 24.** Do NOT apply; Astra fixes the
  pre-dispatch reservation. Neither slice was applied to the active repo (disposable copies only).
- P0.2 Windows fixture: do not re-run (HOME did not isolate USERPROFILE; Astra fixing).
- Verdict is **offline-only**; no Goal/Pi-profile/server/gate changes, no GPU.