# A1_ACCEPTANCE_PLAN (fixed BEFORE results; hypothesis b79c5d0, not A1)

Purpose: independent acceptance plan for the first authorial edit (A1). Astra builds the new dev
contrast + native applied GPU receipt in parallel; this plan does NOT redo their work and fixes the
criteria now so results cannot be rationalized after the fact. No weight edits before target
confirmation + applied receipt. No Strata restart, no holdout opening, no models outside the Pi session.

## (1) Closed panels / groups / versions needed (manifests + hashes only; content/answers NOT read)

Blinded baseline->A1 (dev, author-visible):
- bench/bbeh-hard.json        SHA256 F090D35703AF7F55...  (16115 B)
- bench/bbeh23.json           SHA256 8966A03992C8164D...  (166676 B)
- bench/bbeh23b.json          SHA256 D452CDECF75BA6C1...  (155743 B)
- bench/fail3.json            SHA256 8CD6E60508F4751B...  (6839 B)
- bench/mixed-outcome-4.json  SHA256 BDF0A7D19D7A6EA5...  (32891 B)

Retention (skills preserved A0/A1; run AFTER an accepted A1, blinded):
- trials/regressions/core.json SHA256 B6447BBB5AD7DB9D... (2359 B)  [regression-2048-move]

Frozen / NOT opened by author: official holdout (access rights untouched); leader pointer only:
- leader.json SHA256 D49D11D47F46DB7C... (185 B): adapter_id=null, trial_runtime=80807457..., trunk=Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-strata-trunk.gguf

Versions pinned for the comparison (must be identical on both legs):
- docs/runtime_manifest.json SHA256 BC856357D0904A7D... (2186 B)
- trial_runtime 8080745775ad2d80685eac8c58fb87c8ce6c021a501c3145e59f70e760cd30b1; serve_sha a67d163e09b5801b; engine 0.1.68; resident exe E1635766...F302 (pid owned by user); config-swift-l23-p8083; Max effort=max; token cap per case unchanged.

No new telemetry is created; panels are referenced by the hashes above.

## (2) Distinguishing resolvability gain from format / spend / randomness

Same Max, same config, same budget, same grader on BOTH legs (baseline and candidate):
- FORMAT: identical grader/extraction (research.strict_answer) for both legs; do not change grader,
  oracle, or answer wrapper. A gain that appears only when the grader/extraction changes is rejected.
- SPEND: compare tokens_spent per leg; a gain must not come from extra tokens. Equal-budget paired legs.
- RANDOMNESS: resident engine is non-deterministic BETWEEN separate requests (ca4661f: two identical OFF
  gave different logits SHA). Therefore require WITHIN-PROCESS paired legs (one probe-paired process /
  one lease, session_zero per request) and an A/A noise floor on the same panel; the gain must exceed the
  measured noise (MDE), not a single-run difference.

Acceptance = paired AB/BA on the dev panel at equal budget with applied receipt, gain > noise, retention
panel unchanged. Candidate selected by dev contrast + causal proof, NEVER by holdout.

## (3) Exact outputs and order of further actions

- dev PASS (model solves the contrast) -> NO fit; seek a new mechanism. (SettleBand 3/3 PASS already => STOP_ALL_PASS_NO_FIT.)
- repeatable dev FAIL + GPU proof (request-bound applied receipt) -> ONE authorial edit + comparison
  (baseline vs candidate, same native request / one-process limit), then blinded retention.
- missing receipt / infra -> DO NOT evaluate A1.

Frozen first-changed-action sequence: OFF -> sham -> ON -> OFF. Protective cases: 409 lease_conflict
(retry, not void), cache reuse (base_reused>0 invalidates fresh leg), global last_request displacement
(trials_runner.py:741). STOP if: no target confirmation, no applied receipt, sham==ON, or logits-only change.

## Existing commands / scripts
- submit_trial / baseline_trial (paired legs, adapter_proof per leg), quick_eval (screening), bench_measure,
  flip_table (gained/lost/kept), tools/sync-leader-runtime.py (runtime migration), probe-paired.py
  (--hot-server resident engine), locate_native_cut.py (native prefix, HOT_CAP 8192).
- Proof bridge in source: server.py:874 reads X-Strata-Adapter header per request; server.py:894 verifies
  applied==(adapter_id or off); trials_runner.py:777/789 aggregate adapter_proof; :993 invalid pair on mismatch.

## One ready API contract / the fact actually missing
Contract: submit_trial must return a PER-REQUEST receipt {request_id, applied_adapter, native_done, rollback}
sourced from that request's X-Strata-Adapter header + readback, not the global last_request (trials_runner.py:741).
MISSING FACT: a request-bound applied GPU receipt for the candidate leg (Astra is building it). Until it exists,
A1 is not evaluated.

## Next input (check Astra packages, with hash)
Astra's two packages (new dev contrast; native applied GPU receipt) were NOT present in inbox at plan time
(inbox/lifecycle, receipts, ready-claims, queue empty; owner-ready.json empty). Next concrete input = the first
of these to land in dot-selfedit-inbox; record its SHA256 before use. Do not wait idly: when a package appears,
hash it, bind it to this plan, then run the frozen OFF->sham->ON->OFF comparison on the same native request.