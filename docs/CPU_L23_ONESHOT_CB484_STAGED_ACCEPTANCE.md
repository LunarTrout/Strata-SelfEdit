# CPU acceptance — cb484 L23 one-shot verifier + owner custody baseline (staged review)

Artifact: `Strata_L23_OneShot_cb484_Staged_Review.zip`, SHA256
`216c7939485ea08e650f8234d277601a63c11401014d425770428e7fe36f7e07` — verified match.

Windows source-only review package, **not** a runnable capture or production authorization.
Macro-enabled code has no issuer; generate.cpp owner variable is literal null. GRANT requires real
owner issuer and same dedicated child/pump. No reliance on legacy A0 limits for the new path.

## MANIFEST.sha256 (nested already-accepted components)

- `owner/Strata_Windows_A0_Owner_Actor_ABI_Review_v2_1.zip` `b9c6a9ae…` — accepted at `85416f2`.
- `panel/l23_candidate_capture_draft.hpp` `873cf946…`, `.patch` `27de3cc5…`, `prepare_overlay.py`
  `11458351…` — accepted at `c9bc406` (v2 draft).
- New: `l23_one_shot_extension.patch` `e660ffee…`, `prepare_one_shot.py` `0ffd4868…`,
  `syntax-only.cmd` `6d77be91…`, `MSVC_ZS_RESULT.txt` `b0535311…`, `README.md` `69bbf089…`.

## Source pins verified (read-only, not applied to live checkout)

- stock `src/core/verify.cpp` `f1595a84…`, `include/strata/core/verify.hpp` `77a2519f…`,
  `src/program/generate.cpp` `af696035…`, pinned `build.ninja` `e488bacb…` — match.

## Synthetic CPU acceptance (per README, no GPU)

1. `panel/prepare_overlay.py <source/engine> <panel>` → **PASS** EXIT=0. Panel overlay generated:
   verify.hpp `a4fcb38e…`, verify.cpp `256535f6…`, header `873cf946…` (match prepare_one_shot pins).
2. `prepare_one_shot.py <source/engine> <panel> <root>` → **PASS** EXIT=0. Generated `overlay/`
   (4 files) + `l23_one_shot_extension.patch`.
3. `syntax-only.cmd` (MSVC 14.44.35207 /Zs, `CUDA_VISIBLE_DEVICES=-1`, CUDA 12.8 SDK includes,
   exact pinned cb484 build metadata) → **PASS 4/4**, EXIT=0:
   - `STOCK_DISABLED_VERIFY_TU_ZS_PASS`
   - `DRAFT_ENABLED_VERIFY_TU_ZS_PASS`
   - `STOCK_DISABLED_GEN_TU_ZS_PASS`
   - `DRAFT_ENABLED_GEN_TU_ZS_PASS`

This is /Zs translation-unit compile only — no linking, CUDA execution, registration or running
Strata. Matches Vlad criteria `4c93bce7…`: pinned raw sources/diff/full SHA + exact flags,
macro-off/on /Zs of full verify.cpp + generate.cpp.

## Reviewed counterexample (per README)

verify.cpp 3267-68 caches by T and variants; POS/ID for next run staged at 3859-61. A different
later window of same T can launch successfully without recording any candidate D2D. Never infer
capture from stock graph success or commit fence. The one-shot extension adds: fresh dedicated exec
outside normal graph cache (instantiate never evicts/warms normal slots); refuses cold stock commit
exec, prelaunch, staged/chained/multistage, no true OFF, fallback replay; bounded scratch = fresh
disjoint CUDA allocation (two 4096-float arrays + two int32); fresh positive Record+Sync on concrete
launch stream (not Query); CPU-compiled static_assert negatives (wrong/reused serial, mock
completed-but-never-recorded event). Driver places capture on normal speculative ver.run before
verdict, retains preclamp match bound, separately enforces emitted cap/STOP bound; checks full DEV
prompt row mapping, actual GPU position/input ID, prior selected token, emitted T with positive
stdout write + successful flush; separate OFF readbacks cover selfedit AND projection diagnostic.

## Boundaries respected

No code modified. No Strata EXE/service/network/GPU/holdout/weights/Goal/registration changed.
PASS_CPU_STAGE = new path compiled/reviewed; **not** a real OFF. Owner GO only after separately
agreed ready image + one DEV request. Included v2.1 owner archive is existing authority/STOP
baseline, not a runnable graph bridge; its live path remains disabled and custody fixtures use
legacy A0. Remaining integration: explicit owner-only one-request scientific issuer (actual measured
child/image, durable keeper/STOP ordering), exact transport for same native request/GEN/digest+
selected-row record, trusted pump release, actual owner authorization. Do not treat this zip or a
terminal run as an L23 capture, behavioral parity claim, or grant.