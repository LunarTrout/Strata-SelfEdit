# CPU acceptance: P0.1 retained solo GEN fence (offline review)

Artifact `Strata_P0_1_Retained_Solo_Fence_Offline.zip`, 4722 B, SHA-256
`E0CC5A8439D8688ECED31E5DBA8BFEF108363C0FCAA1A15820D8C09CDF6FD9F2` (verified; owner-confirmed).
Base = `serve/server.py` SHA `6B6BAED0A61EDE7C84B8820F702A6D109F2E9AC605C88EBA19A95A9F993F600E` (verified).
Disposable tree only; no install, no live changes; Goal/Pi-profile/server/gate/GPU/holdout/keys untouched.

| check | result |
|---|---|
| ZIP SHA-256 | PASS |
| base `serve/server.py` SHA | PASS (`6B6BAED0…F600E`) |
| `git apply --check` / `git apply` (disposable) | exit 0 / exit 0 PASS |
| `unittest test_retained_child` (fake child, no engine) | **4/4 PASS** |

Tests: legitimate dispatch uses original child+queue; real-entry swap after trace reads old proc (0 writes);
retired child → no more write; same-PID is not enough (queue swap rejected). The fix retains child+queue+epoch
as one tuple and revalidates under a stable pipe lock before retained stdin write; close retires before STOP.

## Verdict

`P0_1_RETAINED_SOLO_FENCE_OFFLINE_OK` — applies cleanly, 4/4 fake-process tests pass in disposable copy.
Offline-only review slice: does **not** prove batch, HTTP routing/reconfiguration, native load identity, applied
seed receipt, or live shutdown/restart concurrency. No producer here; next native receipt is done separately by
Astras. LIVE NO-GO stands.