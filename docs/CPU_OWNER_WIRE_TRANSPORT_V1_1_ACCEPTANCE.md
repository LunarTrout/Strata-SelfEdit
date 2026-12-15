# CPU owner wire transport v1.1 acceptance (DEFAULT DENY, staging only; synthetic)

Package `Strata_DefaultDenied_Private_Wire_Transport_Stage_v1_1.zip` SHA-256 `11549aacb8cc43981f12a0d9fe767d870056c22dd59753e36a751abc5b68f22e`, size 9583 B. Pinned source found: `Strata\runtime\bin\serve\server.py` raw SHA `6b6baed0…` MATCHES README pin. Extracted to disposable `Strata_DefaultDenied_WireTransport_staging`. Code NOT changed; no Strata exe/service/network port/checkout/native registration/GPU/weights/Goal/holdout touched.

## Synthetic checks — PASS
- **verify_owner_wire.py (7-hunk pinned read-only): `PINNED_APPLY_CHECK_OK hunks=7 normalized_lf_sha256=9d8f7978…`** ✓ against the exact pinned server.py in memory (no apply); rejects wrong raw pin/context. Patched normalized LF matches README pin `9d8f7978…`.
- **smoke_owner_wire.py (CPU smoke, fake pipes/queues, no runtime import): `PINNED_TRANSPORT_V11_CPU_SMOKE_OK`** default-off / wire-T / provisional-DONE / stop-drain excluded / branch write failure / unsupported request / child-FIFO replacement before+during write (no flush, no successor write) / FIFO swap while reading / throwing-and-stalled obsolete callback disconnected (never entered; normal cancellation set). ✓

## Boundaries (per README)
DEFAULT DENY; supersedes v1.0 (apply only against same unmodified source, not on top of v1.0). New module has no env/HTTP/config override, declares hard false, binds no owner handle even if called. NO advisory veto callback in service cancellation or generator STOP/drain path — does NOT implement a live sticky veto; future atomic cancel-through-durable-ACK belongs to the owner authority, not a local flag/callback at DONE. T/GEN/DONE are observer facts only within retained objects; DONE remains provisional, not drain/release/sink confirmation. `canonical_gen_text_sha256` hashes submitted Python GEN text, not Windows pipe bytes or native consumed IDs.

## Still missing (real factory)
An actual one-use owner issuer + same-child private durable sink with sole FIFO, exact GEN/boot/image/process-birth/trunk/case identity, cold OFF, sticky cancel actor linearized through real drain/release/durable ACK, and a proven non-stalling observer. Owner decision needed to identify private artifact/source + full SHA for that issuer and sink. Legacy 040 / live dev v2 helper expose a dev HTTP sidecar (not owner-exclusive factory); pinned 614 TRACE_ONLY readiness is fixture-only owner custody (independent prereg pattern, not live factory).

## Verdict
Wire transport v1.1 synthetic CPU acceptance PASS (7-hunk verify + CPU smoke). DEFAULT DENY staging; NOT a live factory, NOT launch permission, NOT native evidence. No GPU/run/holdout touched; code not changed.