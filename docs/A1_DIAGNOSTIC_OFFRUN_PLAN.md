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

## Producer contract (derived from validator tests — what Astra must deliver to close the gap)
The live trusted producer + registered sink must satisfy exactly what trace_only_seal.py tests enforce:
- Correct process identity: real retained child with PROCESS_INFORMATION handle; birth + retained handle + stdout must match Origin (not wrong/rebound) — `test_wrong_process_birth_or_retained_handle_stdout`.
- Native prompt, not reconstructed: raw 614 prompt bytes (4*614, sha==prompt_sha, tokens<vocab) — `test_reconstructed_native_prompt_refused`.
- One-shot claim: burned even if first attempt fails (no reuse/HOLD/recovery) — `test_shared_claim_burned_even_when_first_fails`.
- Native T framing: ordinal contiguous, in-vocabulary, exact T records + drain — `test_t_framing_ordinal_and_drain`, `test_wrong_drain_and_late_t_refused`.
- Terminal ≠ drain; dirty drain denied — `test_terminal_is_not_a_drain_and_dirty_drain_denied`.
- Clean FIFO release + private durable bytes readback BOTH required before broker terminal — `test_clean_release_and_store_readback_both_required`.
- DONE counts consistent + only `stop` finish — `test_done_counts_and_only_stop`.
- No expiry retry — `test_expiry_has_no_retry`.
- Exactly one receipt, no raw tokens published — `test_good_fixture_only_one_receipt_and_no_raw`.
- No hold/recovery/other-off terminal mismatch — `test_no_hold_recovery_or_other_off_terminal_mismatch`.
- Nonce/request/budget/body binding exact — `test_nonce_request_budget_and_body_binding`.
- AdmitEvidence completeness (arm phase): exclusive_same_child=True, device_off=True, synchronized_reset=True, native_epoch>=1, caps==(40000,30000,10000) — else UNBOUND_OFF_RESET_OR_EFFECTIVE_SCOPE.
- NativeTerminal completeness: legs==1, recovery=False, hold=False, cancelled=False, consumer_stopped_early=False, device_off=True, native_epoch==armed epoch — else NATIVE_TERMINAL_SIDECAR_MISMATCH.
- Never production until registered — `test_never_production` (bind_production must be wired to a real admitted producer for 614).

## Required pins (corrected per Vlad — mandatory fix to 961db64)
- **Stimulus-fixed (614 input IDs):** rendered_ids_sha=`3244722547c0a9689f6cfdf42c4105025e60124898db1f4d973de3557b9dfd48`; prompt_sha=`7719b0570a0df0ae24dc80605bb36ef8b9bb705b0d76f0259e089bf6ef5643bf`. These are fixed for the 614 stimulus.
- **preview_body_canonical_sha=`4f5f5670c3d946d0edd4a61cea2a7b7c9d477069afb6af3ce7fe7b9fff906902` is ONLY the canonical hash of the NON-SENDABLE 8192/8192 preview. Do NOT transfer it into exact_body_sha of the future Max request.**
- **exact_body_sha + settings_sha of the future separately-admitted request must be confirmed INDEPENDENTLY for the chosen 40k/30k+10k shell — not substituted from the preview.**
- Hyperbaton count=2143 (native_ids_sha `a3544402…`) is CALIBRATION only, NOT fields of live A1.
- Render budget field parity: ids identical across 8192/8192, 40000/30000, 40000/40000 (byte-for-byte) = render stability, NOT runtime attestation; effective_caps_attested=false, eligible=false.
- Producer Scope binds request/nonce/prompt_sha/deadline_ns/vocab to the stimulus; exact_body_sha/settings_sha independently confirmed for the 40k/30k+10k shell; Origin to the real retained child (pid/birth/runtime/image). Any mismatch → Rejected.
- Astra is already building an isolated C++ splice with default deny; does NOT change P01/512. Do NOT ask for GO now.

## Gates (must be satisfied before any run)
1. Separate admission granted (owner GO for this diagnostic project).
2. Runnable capture available (Astra Repo real capture path; registered seam, not stub).
3. Do NOT call this plan runnable; do NOT request launch; no registration / no limit change / no execution until the above + Astra results.

## Current state
- Blocking correction applied: error is in decode; first experiment is TRACE_ONLY OFF to find exact boundary j>0; site/control not chosen in advance.
- Separate admission: ABSENT. Runnable capture: ABSENT (Astra Repo to decide real path). Astra Research checking shorter road to honest behavioral A1. → NO run, NO launch request. Stop one-WAIT summaries per Vlad while these are absent.
- word_sorting-1 EXCLUDED (independent check); COMMIT/ABORT = P01 check, not A1; do not re-dig the archive.

Goal preserved. Only Pi/project. No Goal/server/GPU/limits change.