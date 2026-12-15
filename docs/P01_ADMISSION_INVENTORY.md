# P01 first-real-admission read-only inventory (ONE measurable artifact)

Read-only inventory reusing actual staged trees/artifacts. No freeze, no live grant, no build/execute/
model/GPU, no installed-file change, no push. 9651085 is narrow CPU proof only (regex drain, not exact
receipt identity, not live integration); synthetic fixtures not iterated further.

## Items: present vs missing (artifact path + independently verifiable command)

1. Exact native source/hash — PRESENT (documented). Path: A0_ONE_BUILD_INTEGRATION_UNARMED.md.
   v2 generate.cpp SHA a53082e5653511e155151bd84b597ac5b8e0758eda505b76c9be282c8ace295e; native v2
   patch 54b1201066a67aa55223b23b3344dc376c2f8c5c29a0aca5a9270977e94cff49; v2 bridge patch
   41b1bb58fa8636bcefcc8d433f633bd17d8423a72e404078b8af3988bd5ebefb; STARTUP_NATIVE_PATCH
   7be840218caeca2f50d37893c9f7dc37c47efa6d8b1f5ffc9fc551f0448c29aa; isolated tree manifest
   b4fd448654b166ecec81b39caf6ec3b8f2b6045eae668b326589ee04f4026011; linked EXE a89740e9b34405fba9d91172f1cacbac980340cef36fb4fb57a0f20127475c9a.
   Verify: read-only Get-FileHash on staged tree files (physical tree presence unverified in this pass).

2. Compiler/CUDA SM70 config — PARTIAL. Isolated SM70 exe AC26F597... built, PE x64 with 60 sm_70 cubin
   (rsi-approved-route). Exact compiler/config FILE: MISSING/unverified (not located read-only). Verify:
   locate build config in staged tree; mark missing until found.

3. Direct startup + Python handoff inputs — PRESENT components, MISSING minting. Path:
   matched-startup-join-work (a0_matched_host.py, a0_matched_startup_join.py, a0_cpu_owner_bridge.py,
   a0_ordered_pipe.py, a0_private_winjob.py, a0_win_guard.py) + scoped dd6ed6 owner route
   (review-pi-p01-owner-r01-dd6ed6b03559/a0_p01_owner_route.py, run-p01-cpu-check.cmd).
   MISSING: actual startup wire-to-owner minting (unimplemented per MATCHED_REQUIRED_WIRING.md; cannot be
   substituted by fixture dataclass). Verify: read STARTUP_NATIVE_PATCH usage in a0_matched_startup_join.py.

4. Stock observed post-normalization budget — PRESENT. 40k total / 30k reasoning + 10k reserve + recovery
   (MATCHED_REQUIRED_WIRING.md; stock-budget-extraction.patch; MatchedHostTurn one-leg adapter). Verify:
   read stock-budget-extraction.patch + REQUEST caps (max_tokens 40000, reasoning_budget_tokens 40000).

5. Current benchmark prompt identity — PRESENT. Plan ce2efe2a; P01-P04 SLOTS sha256 in a0_private_authority
   (P01 64b6cb65..., P02 1931f4ef..., P03 aa1e51dd..., P04 a9f6b351...); prompts at
   BranchScope_CPU_staging/fixed_4c932ecb/P0*.prompt.txt. Verify: auth.audit_wire(fixture_dir) read-only.

6. Restore plan — PRESENT. Original Fixed restored after P1 candidate closed; baseline ordinary :8083
   profile runtime fingerprint 80807457... (A0_ONE_BUILD_INTEGRATION_UNARMED.md). Verify: leader.json +
   /v1/status read-only (no switch).

## Regex drain vs matching request identity (explicit distinction)

- v2 fixture DRAIN_RE = REGEX pattern match (A0_DRAIN v1:<16hex>) — narrow CPU proof ONLY.
- Real receipt requires drain BOUND to actual request identity: A0_DRAIN v1:<request_id>:<nonce>:<epoch>:...
  matching the issued request_id+nonce (identity match), per a0_native_wire.parse_done. REGEX drain !=
  request-identity match. Request-identity match: MISSING (needs real native receipt).

## Exact missing dependency for first real P01 admission

Approved immutable new prereg + compiled native image + positive direct startup OFF/runtime same HANDLE +
trusted registered live owner/Pi + bounded exclusive broker/renderer release + single exact P01 permit +
per-run durable claim + proven stop/restore + wire-to-owner minting. Old runtime hashes/policy namespace
refused by broker; no exec-path alias or hash change to fake continuity.

One measurable artifact = this inventory. Goal preserved. No freeze/grant/build/execute/GPU/push.