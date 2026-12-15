# CPU acceptance: P0.2 isolated fixture + P0.3 hard-budget followup

Two follow-up fixes from Astras addressing the known issues. Disposable copies only; no live calls,
no engine/service/Goal/Pi-profile/gate changes, no GPU, nothing applied to the active repo.

## P0.2 Isolated Fixture Review

Artifact `Strata_SELFEDIT_TZ_v3_P0_2_Isolated_Fixture_Review.zip`, 18370 B, SHA-256
`97D01A779472F730252B381BBF08AE13A341EAE25BE660DA36B73A6E916EFEFE` (verified). Product patch + source pins
unchanged from the earlier P0.2 review; **fixture-only correction**: both HOME and USERPROFILE scoped to the
new temp dir, `realpath(os.homedir())` must match before importing the Goal hook, originals restored in finally.

| check | result |
|---|---|
| ZIP SHA-256 | PASS |
| MANIFEST.sha256 (6 files) | bad=0 PASS |
| BASE.sha256 (2 source pins) | bad=0 PASS |
| `git apply --check` / `git apply` (disposable) | exit 0 / exit 0 PASS |
| `node --test p02.test.mjs` (Node v26.12.1, **Windows**) | **14/14 PASS** |

This resolves the two Windows failures of the earlier non-isolated fixture (`ecae0ee`): with USERPROFILE also
scoped, `os.homedir()` returns the temp dir and the goal-hook tests pass on Windows (Astra verified Linux 14/14;
Windows now confirmed here). **Windows process-isolation verified held**: the fixture scopes HOME+USERPROFILE
before importing the Goal hook and checks `realpath(os.homedir())`; no stray goal file was created in the real
profile during the run (real goals dir unchanged apart from the active RSI goal). Still a nonmutating offline
review, not a completed P0.2, LIVE NO-GO stands.

## P0.3 ABBA Hard Budget Offline Followup

Artifact `Strata_P0_3_ABBA_Hard_Budget_Offline_Followup.zip`, 4150 B, SHA-256
`9C11DB59F3B601E9D845FB6D12A6469AFE25980D4DBFF3F8A1BDE2884EEC946E` (verified). Apply after base P0.3 ZIP
(`5ef4a474…`); BASE.sha256 pins post-patch files (line-ending artifact vs disk CRLF; apply-check confirms clean).

| check | result |
|---|---|
| ZIP SHA-256 | PASS |
| MANIFEST.sha256 (4 files) | bad=0 PASS |
| base P0.3 patch applied first (disposable) | exit 0 PASS |
| followup `git apply --check` / `git apply` | exit 0 / exit 0 PASS |
| `unittest test_abba_native_wire_review` (disposable) | **8/8 PASS** (matches TEST_RESULT) |

Fixes the independently-reviewed token overrun (cap=19 → 24): pre-checking only accumulated usage let
already-dispatched requests overrun the total cap. Follow-up yields no body, no attempt marker, zero spent in
both finite-cap examples; absence of a strict reservation is now explicit `budget_status=inconclusive_resource`
(existing envelope stays invalid/no publication). No invented reservation: TZ §P0.3 requires input/tool +
reasoning/output accounting; max_context ≠ max generation; a usable native producer must certify/atomically
enforce an upper bound for full rendered input+output before dispatch — the archive intentionally does not
implement that contract or claim real admission. New tests: budget guard does not change ordinary pair; hard
total caps block before first serialized body.

## Verdict

`P0_2_ISOLATED_P0_3_BUDGET_OFFLINE_OK` — both follow-ups apply cleanly and pass in disposable copies
(P0.2 14/14 Windows, P0.3 8/8). Both remain offline-only review slices with LIVE NO-GO; neither admits a real
seeded/native run nor activates promotion. Nothing applied to the active repo; Goal/Pi-profile/server/gate/GPU
untouched.