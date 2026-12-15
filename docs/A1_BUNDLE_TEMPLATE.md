# A1 acceptance bundle template (structure for `a1_l23_check.py`; owner/reviewer produce, author does NOT fill answers)

The frozen gate `a1_l23_check.py` (GATE 9c3d0e36…) validates a bundle of THREE independently-frozen JSON anchors + suite/case pins + per-leg receipts. This template clarifies the deliverable so the owner/reviewer can produce a VALID bundle (reduces acceptance-time rejection). Author (Pi) supplies structure only; real case IDs/oracles/legs stay private to the authorized reviewer/scorer.

## 1. prereg (`strata.selfedit.l23-behavior-prereg.v1`)
Fields: `schema, phase, tensor, runtime, artifacts, bindings, suites, cases, decision, sampling, caps`.
- `phase`: dev | blind. `tensor`: blk.23.attn_output.weight (only first L23 arm).
- `runtime`: model, server, engine, context_native(>=40000), engine_exe_sha256, server_py_sha256, trial_runtime, trial_defaults_digest (all hex64 except names/ints).
- `artifacts`: off_weights_sha256, candidate_weights_sha256 (DISTINCT exact weight identities), adapter_id, candidate_artifact (manifest; components must be only the L23 rank<=4 component).
- `bindings`: trials_runner, research_gate, receipt_gate (pinned official source bytes; receipt_gate SHA == GATE 9c3d0e36…).
- `suites`: name -> {path,sha256} pins of expanded suite bytes.
- `cases`: list (1..512) of case pins {suite, case, family, role(primary|guard), first_arm(off|candidate), input_sha256, oracle_sha256, native_input_ids_sha256}; need >=1 guard and <len guard primary; blind primary arms must include BOTH orders; fresh_replay=true; effective budget max_tokens=40000/reasoning_effort=max/reasoning_budget_tokens=30000/wall=30000.
- `decision`: min_net_wins(>=1), max_losses(>=0), min_gain_families(>=1; blind needs >=2), max_two_sided_p (blind: 0<p<=.05; dev: null).
- `caps`: configured_total=40000, effective_total=40000, effective_reason=30000, answer_reserve=10000 (sum==total). `sampling`: declared sampling params.

## 2. admission (`strata.selfedit.l23-owner-admission-index.v1`)
Fields: `schema, prereg_sha256, launch, legs`.
- `launch`: boot_sha, runtime_id, native_birth_id, engine_exe_sha256, server_py_sha256 (hex64; engine/server SHA must match prereg.runtime).
- `legs`: exactly 2*len(cases) admitted legs {suite, case, arm, nonce, request_sha256}; nonces unique; arm order per case = (first_arm, other).

## 3. evidence (`strata.selfedit.l23-owner-evidence-index.v1`)
Fields: `schema, prereg_sha256, admission_sha256, runner_identity, legs`.
- `runner_identity`: model/server/engine/context_native/trial_runtime/trial_defaults_digest + serve_sha(=server_py_sha256[:16]) + status_ok=true; must equal prereg.runtime-derived identity.
- `legs`: exactly 2*len(cases) verified legs {suite, case, arm, raw_request, raw_response, receipt, runner_leg, producer_evidence_sha}; each receipt validated by behavior_receipt_gate (per-segment native OFF/applied witness bound to SAME request/GEN/nonce; caps configured==effective_total=40000/effective_reason=30000/answer_reserve=10000; Max request; finish_reason==stop; token accounting; segments bind request_id/nonce/native_birth_id).

## Verdicts
BLOCKED_PROTECTED_GUARD (guard leg fails — separate STOP) | DEV_SCREEN_POSITIVE (dev screening) | BLIND_BEHAVIOR_POSITIVE_NARROW (blind: >=2 gaining families + p<=.05) | CRITERION_NOT_MET. promotions_authorized=false, may_launch=false always from this checker.

Status: template only. Actual bundle requires owner GPU grant + live BW1 native receipts + independent reviewer attestation (unseen/oracle). No GPU/run/holdout opened; author does not fill answers.