# CPU acceptance — L23 verifier candidate draft v2 (fixture-only correction)

Artifact: `Strata_L23_Verifier_Candidate_Draft_v2.zip`, SHA256
`76861352811afe088542739aebeeff06a6178113e2bdb8f1ee6484082ed4db36` — verified match.

## What changed vs v1 (`ec78b4ec…`, accepted at `644adbd`)

Fixture-only correction. The original fixture omitted the selected slot in aggregate
initialization; actual cloud execution caught the deterministic rejection. V2 uses named fields,
not source changes. Unchanged from v1 (SHA-identical): `l23_candidate_capture_draft.hpp`
(`873cf946…`), `l23_candidate_capture_draft.patch` (`27de3cc5…`), `prepare_overlay.py`
(`11458351…`), `syntax-only.cmd` (`51ddab23…`). Changed: `README.md` (`7ce18758…`),
`test_l23_candidate_capture_draft.cpp` (`e6a7b862…`).

## Synthetic CPU acceptance (per README, no GPU)

MSVC cl.exe `/std:c++20 /EHsc /W4 /utf-8` compiled the CUDA-free synthetic fixture and **all 17
checks executed successfully**, EXIT=0. (README documents g++ C++20 `-Wall -Wextra -Werror
-pedantic` on cloud CPU; local re-run uses MSVC per available toolchain — no g++/clang++ on this
host.) The 17 blocks cover:

1. observe → skip when not armed (copies==0);
2. encoded + launch + consume success + state==consumed + second consume fails;
3. encoded without launch → consume fails;
4. stale same T, different pos0 → mark_launched fails;
5. stale same T/pos0, wrong token → mark_launched fails;
6. stale device input (token--) → consume fails;
7. ++p → consume fails;
8. ++output_ordinal → consume fails;
9. ++emitted_token → consume fails;
10. committed=false → consume fails;
11. off_at_capture=false → consume fails;
12. fence_complete=false → consume fails;
13. physical_verifier_prediction=false → consume fails;
14. nonfinite sy[2]=inf → consume fails;
15. observe → reject (copies==4);
16. fail=true → arm_draft + observe reject + mark_launched fails;
17. y_capacity=1 → arm_draft fails.

This directly exercises the task's counterexample: cached exec of the same T on another
token/position (blocks 4, 5) and stale/missing fence / wrong handle / uncommitted row / OOM-without-
eviction negatives (blocks 6–13, 17).

## Boundaries respected

Deliberately inert (draft macro = private nullptr field, no setter/authority/sink/endpoint). No
code modified. No Strata EXE/service/network/GPU/holdout/weights/Goal/registration changed. MSVC
whole verifier /Zs evidence unchanged from v1. PASS_CPU_STAGE = only this coverage; does not prove
compile-link, CUDA graph support or execution, runtime GPU memory/source/selection parity, actual
trusted commit integration, device tensor receipt or factor fitness. No legacy A0/Max equivalence.

## Next (per task `95090c01…`)

Astras write all code: runtime device position/token → pre-edit attn32_/bo_ of physical slot →
exact one-shot graph/new fence → actually emitted T. Proper admission needs one approved
request/binary/boot/process/runtime/trunk, exact prefix/GEN/target input row, native emission
ordinal, runtime proof of single owned graph launch + protected scratch identity; fail closed until
exact native row provenance. Separate owner GO only after exact matched runnable identity.