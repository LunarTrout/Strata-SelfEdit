# A1 Diagnostic OFF-Run Plan (614-token multistep) — PLANNED, NOT RUN

Status: **PLANNED ONLY**. Gated on separate admission + runnable capture (both absent). Per Vlad: do NOT register, do NOT change limits, do NOT run anything until those exist. This doc readies the project; it is not an execution and not a capability claim.

## Chosen target (per Vlad, future short road to effect)
- Stimulus: original dev `multistep_arithmetic-0` = **614 native IDs** pre-generation (SHA `3244722547c0a9689f6cfdf42c4105025e60124898db1f4d973de3557b9dfd48`; render path confirmed offline via stock `Service.render_prompt/encode_prompt(store=False)`, calibrated to native Hyperbaton 2143 parity).
- This exceeds the current 512 native cap (+102) → it is NOT a live-run target under current caps; it is the priority stimulus for a SEPARATE diagnostic OFF-run project with its own admission.

## Blocking correction (Vlad, supersedes 474a1cc protocol)
- "Late prefill cut before first emitted token" is **NOT** the A1 cut. The substantive error is **inside generation (decode)**, not prefill.
- Site is NOT chosen in advance; control is NOT ready. Astra Repo decides the real capture path; Astra Research independently checks a shorter road to an honest behavioral A1.

## Corrected protocol — TRACE_ONLY OFF FIRST (no ON/sham/weights)
1. **TRACE_ONLY OFF**: immutable original 614-token Max shell; record the actually committed native IDs/chunks; an INDEPENDENT checker finds the exact action boundary j>0 (first substantive wrong action inside generation). NO ON, NO sham, NO weights in this first experiment.
2. Outcomes: if OFF does NOT reproduce the substantive error → **NO_TARGET** for this run; if there is no request/commit/binding or no exact boundary → **INFRA**.
3. Only AFTER a reproduced boundary: separate activation measurement in the needed decode window, or proven exact replay; THEN ON/sham/rollback as paired arms with mirror check on a distinct unchanged PASS control.
- Exact oracle: registered answer 35 (manifest); grading exact, format-normalized, no meta/format credit.

## Closed one-shot sink — build target (per Vlad, both Astras)
TRACE_ONLY OFF is priority but runnable path ABSENT. Required sink properties:
- **Process identity** bound to the run (not a global/shared handle).
- **Exact request/OFF** pinned (the immutable 614-ID Max stimulus; no substitution).
- **Native T + DONE/DRAIN** captured (committed native IDs/chunks through completion/drain).
- **No reuse / HOLD / recovery** — strictly one-shot.
- Stock trace v2 gap: it sees input + native T, but requires separate permission at startup and returns raw outward → insufficient; the closed sink must not expose raw externally.
- Budget: 40k total / 30k reasoning + 10k reserve (NOT the 8192 counting preview). P01 cap=512 unchanged. Trace-buffer overflow → INFRA, do NOT reduce Max.
- Independent checker then finds exact action boundary j>0 from committed native IDs/chunks; AB/BA global last_request does NOT prove application to a specific request → not A1.

## Gates (must be satisfied before any run)
1. Separate admission granted (owner GO for this diagnostic project).
2. Runnable capture available (Astra Repo real capture path; registered seam, not stub).
3. Do NOT call this plan runnable; do NOT request launch; no registration / no limit change / no execution until the above + Astra results.

## Current state
- Blocking correction applied: error is in decode; first experiment is TRACE_ONLY OFF to find exact boundary j>0; site/control not chosen in advance.
- Separate admission: ABSENT. Runnable capture: ABSENT (Astra Repo to decide real path). Astra Research checking shorter road to honest behavioral A1. → NO run, NO launch request. Stop one-WAIT summaries per Vlad while these are absent.
- word_sorting-1 EXCLUDED (independent check); COMMIT/ABORT = P01 check, not A1; do not re-dig the archive.

Goal preserved. Only Pi/project. No Goal/server/GPU/limits change.