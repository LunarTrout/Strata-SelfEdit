# CPU acceptance: SELFEDIT_TZ_v3 P0.2 request-scoped offline review

Artifact: `Strata_SELFEDIT_TZ_v3_P0_2_Nonmutating_Offline_Review.zip`, 18038 B,
SHA-256 `368D38C491C439DA3DFD3F1CD7B7B73D5E4E5C8B3658D8C3BA5AECC3919790E2` (verified).
Supersedes `66df5d4a…`. Scope: SELFEDIT_TZ_v3.md lines 87–122 (SHA `91aa3fa4…`).
Pinned repo: `SelfEditMCP/pi-extensions` — `persistent-goal.ts` `e01db7a4…`, `selfedit-binding.ts` `32855f58…`
(match BASE.sha256; installed extension differs `15EBD2E9…`, not used).

## Checks (disposable copy only; no extension install, no active Goal write, no Pi/server restart)

| check | result |
|---|---|
| ZIP SHA-256 | PASS (`368D38C4…E2`) |
| MANIFEST.sha256 (6 files) | bad=0 PASS |
| BASE.sha256 (2 source pins) | bad=0 PASS |
| `git apply --check` | exit 0 PASS |
| `git apply` (isolated temp) | exit 0 PASS |
| `node --test p02.test.mjs` (Node v26.12.1, Windows) | 12/14 pass; 2 fail |

## The 2 failures are environmental (Windows homedir), not a patch/source defect

The failing tests (`goal hook integration`, `automatic pump requires exclusive claim`) set
`process.env.HOME=<temp>` and read the goal file from there. On Windows `os.homedir()` returns
`USERPROFILE` and ignores `HOME` (verified: `HOME=C:\fake` → `homedir()=C:\Users\epicc`), so the module
writes the goal to the real profile and the test's read of the temp path hits ENOENT. Astra's REPRO_RESULT
(Linux, Node 24.24) is **14/14 pass**. The patch applies cleanly and BASE pins verify; the logic tests that
do not depend on homedir redirection all pass.

Cleanup: the Windows homedir issue caused one stray test-artifact goal file
(`1553cc62…json`) in the real goals dir; removed (test byproduct, not a real goal). Real goals untouched.

## Verdict

`P0_2_OFFLINE_REVIEW_OK` — SHA/MANIFEST/BASE/apply-check/apply PASS; tests 12/14 on Windows with the 2
failures attributable to the Windows `os.homedir()`/HOME difference (Linux 14/14 per REPRO_RESULT).
This is a nonmutating offline review, **not** a completed P0.2 and **not** a live Pi extension.
LIVE NO-GO stands: broker, propagation request-local token, real abort before HTTP, and request-bound
backend receipt are not confirmed. P0.1 and ABBA prepared separately by Astras.