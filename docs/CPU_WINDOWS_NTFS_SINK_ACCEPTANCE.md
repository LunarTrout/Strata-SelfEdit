# CPU acceptance — Windows private NTFS sink stage (receiver, not live capture)

Artifact: `Strata_Windows_NTFS_Private_Sink_Stage.zip` (12674 B), SHA256
`9a1a1882532e7eba7beca3913b6f37c76c6fe7253f4c35fb6bad4822fb0ad00a` — verified match.

Envelope `ea7e0170a1124fbe80fca7e80ac5a60fb7703019` (owner, 20:36): real Windows/NTFS
private sink — owner-only ACL, write with flush, transfer without overwrite, exact readback;
controlled late veto gives no ACK. This is a **receiver**, not live capture. Old disabled
patches inside (`disabled_wire`, `disabled_native`) are prior accepted diffs for cross-check
only — not re-run (no duplicate CPU runs).

## Synthetic CPU acceptance (per README)

Reproduce command from README, run in disposable staging dir on local NTFS:

```powershell
$env:STRATA_SMOKE_OWNER_SID=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
python -B smoke_win_private_sink.py
```

Result: **PASS** — `WINDOWS_NTFS_KERNEL_SINK_OK protected-owner-ACL actual FlushFileBuffers
no-replace MoveFileEx write-through exact-readback deny-collision deny-stop-before-move-and-ACK`,
EXIT=0.

Coverage confirmed by the synthetic test (payload = 4×U32LE, not native model data):
- fresh directory with protected DACL granting exactly the pinned owner SID; owner/ACE/protected
  status verified through Win32 ACL APIs (`GetNamedSecurityInfoW`, `GetSecurityDescriptorControl`,
  `GetAclInformation`, `GetAce`);
- `FlushFileBuffers` on regular file handles; same-volume `MoveFileExW(MOVEFILE_WRITE_THROUGH)`
  with no REPLACE_EXISTING/COPY_ALLOWED; exact readback + second flush;
- collision rejected without changing existing bytes;
- four negative fence cases (veto-before-move, veto-after-move, no-op move, declined ACK) each
  raise PermissionError and leave **no** returned readback and **no** provisional name;
- final directory contains exactly one receipt.

## Boundaries respected

No Strata EXE, service, network, GPU, registry, weights, Goal, holdout changed. No code modified.
Raw owner SID not emitted. No crash/power-loss or general NTFS namespace recovery tested.
`FlushFileBuffers` here is on regular file handles, not a fabricated NTFS directory fsync.
A file without authoritative ACK is not evidence even if it survives an I/O/cleanup failure.

## Next measurable Astra artifact (per envelope)

Join private same-GEN witness → existing single logical `lines_q` → release/STOP → NTFS ACK.
Pins retained in README: `serve/server.py` raw `6b6baed0…`, patched LF `9d8f7978…`; cb484
`generate.cpp` raw `af696035…`, target LF `0b24a888…`. Binder stays default-denied; no launch
permission before matched build proven.