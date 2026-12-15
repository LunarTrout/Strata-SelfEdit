# CPU custody v2.1 acceptance (synthetic ACK model only)

Package `Strata_Capture_Custody_v2_1_CPU_Reviewed.zip` SHA-256 `024c363bf7b319aeddb29d5944a4ae5761e31f2e76a415eff1d09aaf15bf88d6` VERIFIED match, size 10366 B. Extracted to disposable `Strata_Custody_v2_1_accept_staging`. Ran ONLY Python unittest per README in isolation; code NOT changed; past CPU acceptances NOT repeated.

## unittest discover — 16 PASS (exit 0)
- `test_custody_receipt_v2.Custody` (10): exact identity custody success only after ACK; wrong GEN/request/child rejected at each terminal edge; DONE rejects zero/missing target; last T missing cannot pass even after target; missing classification/fence sticky; native EOS/STOP/hold/cancel not success; nonclean drain/reuse does not prepare; wrong/stale ACK denies; wrong wire native content/role; each STOP window before durable ACK vetoes.
- `test_ingress_v2_1.MalformedIngress` (6): malformed nested key on T/native/owner -> veto (sticky custody error, NOT AttributeError); dict row sticky custody error; malformed plan fails before creating flight; missing fields + foreign veto fail closed; terminal/drain/release wrong dict+bools sticky; ACK requires exact type + bool fields never truthy numbers.

## Vlad's points confirmed
- Previous malformed row now turns the WHOLE acceptance into vetoed (sticky custody error / owner veto), not a crash.
- Repeat of a correct row is rejected (nonclean drain/reuse does not prepare; wrong/stale ACK denies).

## Verdict
Synthetic ACK model CPU acceptance PASS (16 tests). This is ONLY a synthetic ACK model; NOT proof of a real private sink/cancellation; NOT launch permission. The unregistered C++ splice remains unchanged and disabled. `off_receipt.py` byte-identical to earlier 2b8efe9c…. Real factory still gated: needs one owner-controlled actor/transaction proving ordered native T/DONE + sole FIFO drain/release, no re-use, sticky owner veto at every boundary through durable ACK, private durable readback/commit (no publish if veto), boot/PID/birth/runtime/image/trunk + exact request/GEN/custody nonce; only separate owner permission can authorize any eventual run.

## Constraints honored
Real holdout/weights/Goal/Strata EXE/GPU/server untouched; no launch; code not changed; past acceptances not repeated.

Byte-identity verified: `off_receipt.py` SHA-256 == `2b8efe9c6ee58be49e74dab599c3cce37c75ce2e8a2b2ab145df9016a4179283` (matches README claim) -> the reused exact-prefix natural-late row verifier is UNCHANGED in custody v2.1.