# P01 missing real-native binding checklist (one actionable artifact)

PASS_CPU_PREPARE_ONLY confirmed (a0_startup_to_prepare.py + cpu-startup-to-prepare.log): proven actual
prepare (post_prepare_total 40000 / post_normalization_reasoning 30000 = matched 40k/30k), same_child
true, exact_fixture_exit 0, physical_stdin_accesses 0, native_writes 0 (zero stdin/GPU), foreign child
rejected before prepare, produced_a0_receipt false, may_submit false. Compared against manifest
startup-verification-manifest.json: status PRIVATE_NATIVE_BOOT_OFF_STAGED_CPU_ONLY_NOT_ADMITTED,
linked=false, gpu_run=false, live_admitted=false, object_compile=PASS, syntax_only=PASS.

## Five startup/prepare input pins vs manifest (present CPU / missing real-native)

1. Owner identity (owner is self._owner) — CPU proven; MISSING real-native: trusted registered live
   owner/Pi binder.
2. Startup proof bound (proof is BoundStartup self._proof, gate_sha==off.receipt_sha) — CPU proven;
   MISSING: real native startup OFF proof on compiled exe (gpu_run=false).
3. Same child proc (svc.engine.proc is self._proc, witness.birth==native_birth) — CPU proven
   (same_child true); MISSING: actual isolated child via trusted retained PROCESS_INFORMATION pair.
4. Capacity match (svc.engine.max_context==proof.ready_capacity) — CPU proven (40k/30k); MISSING: live
   runtime capacity attestation on admitted binary.
5. Lease ownership (owns() True, job.owner_contains_running) — CPU proven; MISSING: positive sole-job
   membership on same HANDLE before resume (real_job_native_startup_validated=false).

## Actionable missing real-native bindings (ordered)

1. Link host object 50e7b700a2f8914c58f5df60273eb533d35b8fd4e591537a0c1995ca08400b0c into an actual
   executable (manifest linked=false; host_object_bytes 30575336, object_compile PASS only).
2. Owner-approved production build catalog binds exact exe hash to reviewed startup patch
   7be840218caeca2f50d37893c9f7dc37c47efa6d8b1f5ffc9fc551f0448c29aa + actual runtime (no exec-path
   alias, no hash change to fake continuity).
3. Real native startup OFF proof: INFO a0_private_reset=1 + READY adjacency observed on the compiled
   exe with both-gate OFF (gpu_run=false, live_admitted=false currently).
4. Wire-to-owner minting: implement production owner binding (bind_production currently raises
   UNARMED_NO_PRODUCTION_NATIVE_REPLAY_AND_OWNER_BINDING).
5. Positive sole-job membership + actual launcher on same HANDLE before resume; proven stop/restore.

## Status

GPU P01 and RSI are NOT done. Native side staged CPU-only, not admitted/linked/run. No build/GPU/
weights/network/grants/push performed. Goal preserved.