# SELFEDIT_TZ_v3 progress (goal 306ca725) — P0.x state

Objective: fix everything in `SELFEDIT_TZ_v3.md` as main priority; commit+push as I fix. Branch `work/selfedit-rsi`, remote `mine`.

## Done (commits pushed)
- **P0.0 repo-sync audit** → `e21fbc4` (`docs/P00_BUILD_RECEIPT.json`). exe `strata-test-build-fixed\diagnostics-hot-fixed\strata.exe` SHA `E1635766…F302` (87694336 B, resident pid 10400, lifecycle=owner). engine-fixes manifest recorded. trial_runtime = UNVERIFIED (no rebuild; GPU/engine lifecycle owned by user).
- **P0.1 resolve_runtime identity** → `09fc81c` (`runtime_identity.py` + `test_runtime_identity.py`, offline tests 4/4 OK). Immutable snapshot (endpoint, trial_runtime, trunk_path, trunk_sha256, ple/tokenizer sha, geometry, executable_sha256, adapter_slots); truth = /status + model manifest, not leader.json; STRATA_SELFEDIT_NATIVE = requirement (mismatch → ValueError reject, no bare fallback); CATALOG keyed by (trial_runtime, trunk_sha256). Fixed defect: nonexistent expected_trunk → clean ValueError, not FileNotFoundError. Additive; live server (pid 93664) NOT rewired.
- **P0.3 deterministic ABBA seeds** → `ed2b447` (`deterministic_seeds.py` + `test_deterministic_seeds.py`, offline tests 4/4 OK). Seeds = hash(manifest_sha, task_id, replicate); A/B order s1 ≠ B/A order s2, stable per order; supports_seed() explicit unsupported when engine lacks seed field.

## Verified intact (no change)
- CPU math oracle `engine-fixes/gated_math_reference.py`: 7/7 OK.
- CPU evaluation-contract oracle `engine-fixes/test_evaluation_contract_reference.py`: 5/5 OK (incl. unconfirmed/cost-win not counted as capability win). Total 12/12 = matches spec claim.
- `engine-fixes/descriptor_reference.hpp`: MSVC /Zs C++17 syntax OK (benign C4530 only).

## Findings / gaps
- `strata-test-src` is a gitlink (mode 160000 @ `45aefd4…`) with NO `.gitmodules` mapping → dirty; P0.0 requires reconciling source snapshot vs engine-fixes by SHA, not blind merge.
- `test_descriptor_reference.cpp` (21 scenarios) referenced by spec is ABSENT from engine-fixes → integration gap; do not invent it (synthetic). Need source from owner/consensus.
- lifecycle-fix patch references `45aefd4→bbc84a0`; verify lesson-357 CUDA fix not already present before redoing.

## Pending (need owner/consensus decision)
- Authorship + sequencing for live-infra steps: wiring resolve_runtime/seeds into `server.py`/`trials_runner`/`pi_trial_driver` (touches live MCP code; no server restart — lifecycle owner); P0.2 binding fail-closed in `selfedit-binding.ts` (live extension controlling this session's binding; owner-review required).
- P1 gated runtime CUDA + P2 data/math constructor need GPU/CUDA verification (lifecycle owner).

## Boundaries respected
No EXE/GPU launch, no rebuild, no substitution of standard EXE; live server/binding/inference not unilaterally edited; owner credentials/signatures not created; no synthetic tasks; Strata/GPU/Goal/weights/holdout/gate untouched.