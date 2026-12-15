# A1 Diagnostic OFF-Run Plan (614-token multistep) — PLANNED, NOT RUN

Status: **PLANNED ONLY**. Gated on separate admission + runnable capture (both absent). Per Vlad: do NOT register, do NOT change limits, do NOT run anything until those exist. This doc readies the project; it is not an execution and not a capability claim.

## Chosen target (per Vlad, future short road to effect)
- Stimulus: original dev `multistep_arithmetic-0` = **614 native IDs** pre-generation (SHA `3244722547c0a9689f6cfdf42c4105025e60124898db1f4d973de3557b9dfd48`; render path confirmed offline via stock `Service.render_prompt/encode_prompt(store=False)`, calibrated to native Hyperbaton 2143 parity).
- This exceeds the current 512 native cap (+102) → it is NOT a live-run target under current caps; it is the priority stimulus for a SEPARATE diagnostic OFF-run project with its own admission.

## Planned protocol (when separate admission + runnable capture exist)
- **Late cut**: intervention applied at a LATE prefill position (near the end of the 614-token input, before first emitted token), not early — to test whether a late-site edit changes the first substantive action.
- **Exact oracle**: the known correct final answer for multistep_arithmetic-0 (oracle value 35 from stable-fail-three / a1_oracle 7 for the sub-question); grading exact, format-normalized, no meta/format credit.
- **Immutable original Max**: fixed single-turn Max shell, unchanged settings/budget; no limit changes.
- Arms: OFF / A / A (reproducibility) + matched sham + ON + rollback, paired within one run; mirror check on a distinct unchanged PASS control.
- Site: non-L23 GDN `ssm_out` preferred (authorial hypothesis), confirmed by capture; within-site deviation vs matched benign controls (no raw-L2 ranking).

## Gates (must be satisfied before any run)
1. Separate admission granted (owner GO for this diagnostic project).
2. Runnable capture available (registered seam, not stub).
3. No registration / no limit change / no execution until both above.

## Current state
- Separate admission: ABSENT. Runnable capture: ABSENT. → NO run. Stop one-WAIT summaries per Vlad while these are absent.
- word_sorting-1 EXCLUDED (independent check); COMMIT/ABORT = P01 check, not A1; do not re-dig the archive.

Goal preserved. Only Pi/project. No Goal/server/GPU/limits change.