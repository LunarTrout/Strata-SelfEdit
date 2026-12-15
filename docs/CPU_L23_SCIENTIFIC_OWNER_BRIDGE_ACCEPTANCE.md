# CPU acceptance — L23 scientific owner bridge staged (Windows CPU fixture only)

Artifact: `Strata_L23_Scientific_Owner_Bridge_Staged.zip`, SHA256
`a074daebb5124a5025af314e9ad55264dd71944e51677f93cbb37806f42eaa22` — verified match.

Windows CPU fixture only. No raw tensors included. Actual engine bridge hard disabled. Builds on
the exact one-shot source package supplied inside the archive.

## MANIFEST.sha256 (nested already-accepted components — not repeated)

- `one_shot/Strata_L23_OneShot_cb484_Staged_Review.zip` `216c7939…` — accepted at `2c220bb`.
- `MSVC_ZS_RESULT.txt` `b0535311…`, `syntax-only.cmd` `6d77be91…` — same as one-shot (native /Zs
  unchanged); old CPU tests not repeated per Vlad rule.
- New: `l23_scientific_bridge.patch` `6a6ffaa6…`, `prepare_scientific.py` `bc5ff781…`,
  `serve/l23_scientific.py` `35f784be…`, `serve/scientific_standin.py` `b197268e…`,
  `serve/selfedit_owner_capture_actor.py` `85937c63…`, `serve/win_private_sink.py` `9cd6b38f…`,
  `smoke_l23_scientific.py` `08e9c59a…`, `WINDOWS_CPU_RESULT.txt` `4b4677d3…`, `BUILD_NEXT.md` `70e808d9…`.

## Synthetic CPU acceptance (per BUILD_NEXT, no GPU)

`smoke_l23_scientific.py` (STRATA_SMOKE_OWNER_SID = current user, local private NTFS fixture ACL,
direct base Python image) → **PASS 14/14 modes**, EXIT=0:
good, hold, wrong-gen, row, output, offset, dirty-drain, cancel, late-stop, shape, window, serial,
prefix, retention.

Coverage of the new seam:
- `scientific_stage_entry()` raises Reject (real entry accidentally disabled);
- startup preloaded scope; one normal GEN hashed before dispatch; same verified physical QSA row/T;
- authenticated readonly L23ROW2 envelope (canonical full header digest checks, independent
  shape/order and per-tensor hashes, accepted/retained row plus native prefix);
- joined sole pump EOF and retained-child exit before owner keeper ACK;
- good/hold produce ack + `checked_recovery` returns meta/raw (len 24576, terminal hold/stop);
  same issuer rearmed → Reject;
- forged shape/window/serial/prefix/retention/wrong-gen/row/output/offset/dirty-drain/cancel/
  late-stop → Reject with no recovery residue.

Raw 699 IDs exceed the historical 512 prompt cap; cap 50k, HOLD for hold mode. X4096 prequant and
Y2048 unedited Wo are fixture scope; native checks actual runtime metadata against scope rather than
accepting a 1x1 shape. Fixture evidence embeds `windows_cpu_fixture_only`.

## Boundaries respected

No code modified. No Strata EXE/service/network/GPU/holdout/weights/Goal/registration changed. Never
treat synthetic tensors/backed custody as model factors, real owner authorization or an installed
image. No raw tensors sent in package or Pi. PASS_STAGE = scientific bytes+terminal pass from one
agreed chain into custody within the stand; this is **not** a real OFF and gives no owner GO.

## Before an isolated model build (per BUILD_NEXT)

Implement and pin the trusted launcher admission on a distinct dedicated image, not stdio/
FILE_TYPE_PIPE on stock server. Use inherited restricted private handle and pinned owner public key
to verify expiring one-use signed launch bootstrap and request. Measure loaded executable, boot,
trunk, exact source/model/geometry and retained process/pipe identities independently from bootstrap
strings. Bind production evidence to its own namespace/key and true owner STOP to recoverable owner
authority. Do not request GPU or actual GEN approval until exact scoped build and trusted launcher
exist.