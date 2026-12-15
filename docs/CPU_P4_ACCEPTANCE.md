# CPU P4 v2 + OFF capture acceptance (synthetic CPU tests only)

Package: `Strata_CPU_P4_v2_and_OFF_Capture_30e3ae5c.zip`, SHA-256 `30e3ae5c37b6a5cc4464a16b9a44831f4fe1506c9697fd132a4a3fcd89f8d0a1` VERIFIED match, size 17712 B. Extracted to disposable `Strata_CPU_P4_v2_OFFCapture_accept_staging`. Accepted ONLY on synthetic CPU tests; no engineering code written.

## strata_capture_cpu_handoff — unittest 7 OK
- `test_same_digest_replay_is_not_natural`: replaying P||G as prompt yields same prefix digest + next token at r=4 but DIFFERENT origin -> rejected for natural-late evidence. Confirms Vlad: current prefill is NOT natural generation; CPU receipt does NOT permit launch.
- Also OK: exact_late_row, first_emitted_belongs_to_prompt_boundary_not_late, no_drain_substitution, prompt_pin_uint32, rejects_bad_coordinates/exact_bytes, rejects_identity_veto/no_off.
- Status: standalone consumer contract + synthetic tests; NOT an engine hook, installed binary, owner authorization, runtime/GPU verification, execution evidence, or A1 result.

## strata_p4_safe_oracles — all PASS
- `independent_witness.py` PASS (determinacy, projected ambiguity, UNSAT, cap, definition-order, sign-test bounds). Hypothetical iid power: n=6 0.000244, n=12 0.02517, n=24 0.13462, n=46 0.32328 (matches REVIEW_CHECKLIST sensitivity examples; not fitted estimates).
- `consensus_differential.py` PASS (164 synthetic WOL systems, 4 Dyck controls vs candidate oracle).
- `unittest discover` 13 OK, incl `test_exposed_never_credit`, `test_later_exposed_never_credit`, `test_object_counting_exposure_never_credit` -> exposed/revealed cases are NEVER credited for the blind panel. Confirms bbeh23b/multistep_arithmetic-1 (revealed after build, over denylist v2) = dev-only, not a blind candidate.
- SHA256SUMS: 7/7 files verified, 0 mismatches.

## Constraints honored
No engineering code written; blind cases/conditions/answers NOT read or published; revealed IDs dev-only; GPU/EXE/server/weights/Goal/gate untouched; no launch.

## Verdict
CPU ACCEPTANCE PASS on synthetic tests. This is NOT panel clearance, NOT independence proof, NOT a runnable/capability result, NOT A1. Blind panel still requires an independent reviewer issuing admission/hashes (NOT answers to the author); without it blind is not ready. P4 independent-checker boundary: reviewer gives only допуск/хеши.

## Benchmark source SHA-256 pins (for reviewer metadata `benchmark_source_sha256`)
- `bench/bbeh23.json` = `8966a03992c8164d2fdc53994a672cc88f33a92e382aa2218ce31c69eb83bbaf` (166676 B).
- `bench/bbeh23b.json` = `d452cdecf75ba6c198c78d6114f93d41af933df291feb4f4662ad53297e727b3` (155743 B).
Source integrity pins only; no blind case content read or published. Reviewer must independently attest unseen + oracle receipts before generating redacted metadata.