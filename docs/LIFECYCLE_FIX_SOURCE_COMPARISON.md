# Lifecycle-fix source comparison (READ-ONLY audit, lesson 357)

Task (Vlad 22:16): compare active source snapshot vs `engine-fixes/lifecycle-fix-45aefd4-to-bbc84a0.patch`;
return exact revisions/hashes + one fact on lesson 357 (fix present / absent / source not comparable).
No patch applied, no merge, no GPU, no server restart, Goal untouched.

## Revisions / hashes

| artifact | SHA-256 |
|---|---|
| `engine-fixes/lifecycle-fix-45aefd4-to-bbc84a0.patch` | `4CED2CDC95B6CA021EC01C14760754BA8BEA8A8EB89A2C4608AC86D7B117C111` |
| active `strata-test-src/engine/src/kernels/cuda/projection_diagnostic.cu` | `4C66986706836D4F5F253A4EA833242665350293A82D0E8D7E3A1D1D2E589EF6` |
| active `strata-test-src/engine/cmake/strata_gpu_engine.cmake` | `8AAAF677ECDF4632BDF23518A446F06D542F57396877736C6244775018DB7027` |
| active `strata-test-src/engine/include/strata/core/selfedit.hpp` | `D1EED8DF2A80B802AA161118FC9C30A93BE3F3787DCBF114AE0804D429E80F53` |

Patch revisions: base gitlink `45aefd4b0a319fe70629ee4d2c7d7aa33d417de1` → target `bbc84a0`.
`strata-test-src` is a gitlink (mode 160000) with no `.gitmodules` mapping; working tree is dirty (`M`)
and already carries the fix beyond the recorded base commit.

## Fact on lesson 357

The lifecycle-fix patch's CUDA changes are **ALREADY PRESENT** in the active source snapshot — all three
parts verified by line-level grep:

1. `projection_diagnostic.cu` lines 353–356: `namespace selfedit_v2 { kThreads=128, kMaxRank=64,
   kNormEps=1e-12 }` with comment "Reference operator from engine-fixes/factored_v2_reference.cuh (TZ 3.1),
   inlined for the build" — matches patch hunk `@@ -349,6 +349,142 @@`.
2. `strata_gpu_engine.cmake` line 72: `$<$<BOOL:${STRATA_ENABLE_CUDA}>:src/kernels/cuda/projection_diagnostic.cu>`
   — matches patch cmake hunk.
3. `selfedit.hpp` lines 10–12 / 25–27: `int layer(); int width(); bool reload(...)` declarations + inline
   stubs — matches patch selfedit.hpp hunk.

**Conclusion:** relative to the active source snapshot, the lesson-357 CUDA fix is **present** (not absent).
Caveat: lesson 357's claim concerns the local *exe*; source presence does not by itself prove the resident
exe (`E1635766…F302`) was built with it — exe build provenance is not comparable read-only without a rebuild
(not performed). For the source-vs-patch comparison Vlad requested: **fix present**.