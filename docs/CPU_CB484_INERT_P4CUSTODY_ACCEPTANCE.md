# CPU cb484 inert trace + P4 custody acceptance (synthetic only; code not changed)

Package: `Strata_cb484_Inert_Trace_and_P4_Custody.zip`, SHA-256 `60fca6c04a64170589d8bc2fd048794f2ed2822175f5d102b314b4f0e268cf6b` VERIFIED match, size 15291 B. Extracted to disposable `Strata_cb484_Inert_P4Custody_accept_staging`. Ran ONLY synthetic checks per README; code NOT changed. V3 NOT repeated.

## Synthetic results — PASS
- **P4 custody `test_review_redacted_pins.py`: 5 OK** (V3 `panel_preflight` on PYTHONPATH). exact pins delegate to V3 -> PASS_METADATA_ONLY; no trust pin -> NO_TRUSTED_POLICY_PIN (INFRA); changed syntactically-valid policy -> POLICY_PIN_MISMATCH; repinning metadata bytes / reused receipt / extra field -> INFRA. Pi receives only aggregate status/counts; real metadata stays with the external reviewer; NO answers, NO bare hashes.
- **Inert native seam `test_natural_trace.cpp`: MSVC cl /std:c++20 /W4 /WX compiled + RUN_EXIT=0.** "CPU seam checks passed: inert endpoints, native alignment/U32LE, wrong prompt/identity/OFF, forced/phase/spec reject/drain, off-by-one, terminal order and late veto." Standalone host test; NOT a Strata EXE, NOT full-engine compile, NOT launch permission. Owner plan null, sink unavailable, production preview not compiled.
- **Inert cb484 serial splice**: serial-only, default-disabled; patch NOT applied to working checkout; MTP/spec NOT disabled; header is a new file under include/strata/core in a disposable copy only. No path runnable/enabled/registered/owner-approved.

## Constraints honored
Real blind cases/GPU/EXE/server/Goal/weights/gate untouched; no launch; splice not applied to checkout; V3 not repeated.

## Verdict
Synthetic CPU acceptance PASS for P4 custody (5 OK) + inert native seam fixture (RUN_EXIT=0). This is NOT a ready EXE, NOT full-engine compile, NOT launch permission, NOT a capability result.

## ONE concrete missing prerequisite
The exact cb484 `generate.cpp` raw source (SHA-256 `af696035…`) is ABSENT from the available checkout (`strata-test-src/engine/src/program/generate.cpp` = `b758c9da…`; sycl variant = `9160772f…`). Therefore `verify_serial_splice.py`'s pinned-apply re-check (3 hunks against the exact raw source -> normalized-LF result `fd4eda66…`) CANNOT be run locally. Supplying that exact cb484 source bytes is the single missing prerequisite to complete the inert-splice verification.