# CPU acceptance — L23 verifier candidate capture primitive (OFF research draft, deliberately inert)

Artifact: `Strata_L23_Verifier_Candidate_Draft.zip`, SHA256
`ec78b4ecdfa3b27f05e755b5085c02ea5cd1bcb32b513de39857e4756e2c4ebd` — verified match.

This is the "selected physical row verify.cpp → committed T" candidate for the RSI factor path.
It is an OFF research draft, **deliberately inert**: stock compilation contains no hook or field;
the explicit draft macro compiles a private nullptr field without setter, authority, sink,
endpoint, or armed configuration. The capture primitive is a state/metadata gate, not evidence
that CUDA ran or that an owner authorized anything. No Strata executable, CUDA job, or model
request was run. No legacy A0/Max equivalence claimed.

## Source pins verified (read-only, not applied to live checkout)

- cb484 `src/core/verify.cpp` raw SHA256 `f1595a842f7b3f72fafaae876c1bef0a065b6da3cb816ae0869f8688d9d7ad03` — match.
- cb484 `include/strata/core/verify.hpp` raw SHA256 `77a2519fd66cff5b13716fb60e08aca15b87b12683cf03db32b818b7d926f5db` — match.

Exact QSA seam after Wo matmul, before both projection-diagnostic and selfedit edits. In the
actual verifier storage, x=`attn32_[t*NH*HD]` after attention gate and before input quantization
representation (F32 source buffer), y=`bo_[t*N]` baseline output of Wo; both float32 (not the
quantized xq_ bytes). Device row = int32 `step_[t*kStepCount+kStepPos]`; native token input =
int32 `tok_[t]`. Selected t is an approved private slot inside [tb, te); draft emits exactly four
same-stream D2D copies, once, to externally preallocated private device scratch. At most 4096 F32
elements per tensor plus two I32 metadata cells; shipped no allocation and no I/O route.

## Synthetic CPU acceptance (per README, no GPU)

1. `prepare_overlay.py <cb484 source/engine> <stage>` → **PASS** EXIT=0. Refuses mismatched source
   SHA/anchors; created overlay + patch. Patch SHA `27de3cc59182354378984669ba7e3410a77bfca24bbdcfcca60b25745780f99b`
   and header SHA `873cf94698c8b84a11d5bebed7a990d96d839636e79fd37de4af37386595ee00` match SHA256SUMS.
2. `syntax-only.cmd` (MSVC 14.44 /Zs, `CUDA_VISIBLE_DEVICES=-1`, real cb484 CMake defines/geometry/
   CUDA 12.8 headers) → **PASS 3/3**, EXIT=0:
   - `STOCK_DISABLED_VERIFY_TU_ZS_PASS` (default macro state)
   - `DRAFT_ENABLED_VERIFY_TU_ZS_PASS` (draft macro state)
   - `PURE_CPU_SYNTHETIC_TU_ZS_PASS` (`test_l23_candidate_capture_draft.cpp` pure CPU fixture:
     selected nonzero slot, same-T stale position/token, incorrect copied position/token, wrong
     output ordinal, noncommitted/non-OFF/non-fenced/nonphysical row, selected/emitted mismatch,
     nonfinite tensor, partial copy failure, duplicate capture)

Warnings only (C4996 getenv/fopen/sscanf, C4477 fprintf, C4244/C4456); no errors.

## Boundaries respected

No code modified. No Strata EXE/service/network/GPU/holdout/weights/Goal/registration changed.
Draft is inert (no setter/authority/sink/endpoint/armed config). This does **not** prove
compile-link, CUDA graph support or execution, runtime GPU memory/source/selection parity, actual
trusted commit integration, device tensor receipt or factor fitness.

## Proper future admission (per README)

No authorized GEN or live code included. Trusted owner integration must provide one approved
request/binary/boot/process/runtime/trunk, exact prefix/GEN/target input row, native emission
ordinal, runtime proof of single owned graph launch and protected scratch identity. No stale
tickets, no unrelated window reuse. Input token belongs to row t, not the selected next token.
Matching physical verifier candidate must be selected and emitted after the true commit fence
under OFF. Seed/bonus/replacement/rollback need explicit exact native row provenance; until then
fail closed rather than relabel. Rejected/uncommitted/ambiguous/mismatched rows discarded;
in-flight private buffers quarantined through verified drain before cleanup. No proof issuer in
this artifact; only owner-private external authority may publish after separately verified
row/tensor custody and sinks.