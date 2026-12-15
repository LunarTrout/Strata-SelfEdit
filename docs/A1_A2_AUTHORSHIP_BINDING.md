# A1/A2 authorship binding contract (hash chain)

Required by route step 4 (A2): "Сохранять связь запроса автора с предложением и байтами правки;
не переупаковывать старые факторы." This defines the verifiable link so an edit is provably
authored by the active Qwen under the current version, not repacked history.

## Chain (each node SHA256, bound to live runtime)

1. `author_request` — the authorial prompt/hypothesis text Qwen emits (mechanism/site/candidate).
   Hash: `H_req = sha256(author_request_text)`. Must carry `runtime_sha256 == <live Fixed>` and
   `version == b79c5d0` (current authoring version). No answer injection, no teacher-forcing.
2. `proposal` — the packer call derived from the request (`pack_factored_adapter`/`write_adapter`
   entries + scale). Hash: `H_prop = sha256(canonical(proposal))`. Verifier checks `H_prop` is a
   deterministic function of `H_req` (same request → same proposal), i.e. request→proposal link.
3. `factor_bytes` — the packed adapter artifact (factors + gate/norm fields). Hash:
   `H_bytes = sha256(adapter_manifest)`. Verifier checks factors are NEW (not repacked old factors):
   `parent` lineage recorded; if `parent` reused, the new entries must differ from parent's bytes.
4. `applied_receipt` — request-bound GPU readback of actual application (X-Strata-Adapter applied ==
   candidate id on the SAME request) + honest rollback (`off` returns base bitwise). Hash
   `H_appl = sha256(receipt)`. Must bind `runtime_sha256 == <live>` and `request_id`.

## Verification rules (cheap local controls, CPU where possible)

- Chain integrity: `H_req → H_prop → H_bytes → H_appl` all present and mutually bound; any break =
  reject the edit (fail closed).
- Runtime binding: every node's `runtime_sha256` equals the live Fixed runtime; historical-runtime
  nodes are provenance only (evaluator fail-closed, research_gate.py:146/201).
- Reversibility: `off` leg bitwise == base leg (within-process paired); sham leg == off (sham gives
  same → discard mechanism, route step 3).
- No repack: A2 factors must not equal A1 factors byte-for-byte unless a deliberate no-op control.
- Authorship: `H_req` produced by the active Qwen in-session; Astras write engineering code and
  independent checks, never choose the edit.

## Status

Contract defined pre-experiment. Not yet exercised: needs a localized dev FAIL + request-bound GPU
receipt (A1 dev-contrast `3bfb5925` parked native-cache-unproven). No weights changed, no restarts.