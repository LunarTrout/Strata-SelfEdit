# CPU acceptance — Windows A0 owner actor + same-GEN witness ABI review v2.1 (DEFAULT DENIED)

Artifact: `Strata_Windows_A0_Owner_Actor_ABI_Review_v2_1.zip`, SHA256
`b9c6a9aef9fd56bd3e9953f518707098427c713c7c5474ddcb7a5fd1b48eeab2` — verified match.

This is a connected disposable-source transport milestone, **not** a Strata run, live P1/P2 or
normal Fixed Max/614/A1 result. Child IDs and fixture boot/trunk fields are synthetic; no
production identity invented. No Strata executable, service, network, GPU, holdout, weights,
Goal, or real registration changed. Native and host defaults remain disabled independently with
no HTTP/env override in these patches.

## Input pins verified (read-only, not applied to live checkout)

- cb484 `generate.cpp` raw SHA256 `af6960359559a7a282c404c46879ea1050c49e1a6bd3d46d105770a332e05d1e` — match.
- `serve/server.py` raw SHA256 `6b6baed0a61ede7c84b8820f702a6d109f2e9ac605c88eba19a95a9f993f600e` — match.

## Synthetic CPU acceptance (per README, no Strata launch)

1. `verify_host.py <server.py> host_private_a0_entry.patch` → **PASS**
   `PINNED_APPLY_CHECK_OK hunks=1 normalized_lf_sha256=f2f481540c01b2b27bb5cf3c94bf84219b86c4527c5dabdadf08de7b260f1da4`
   (matches README patched-LF pin). One hunk adds private `owner_capture_stage_v1` only; no HTTP
   endpoint, stock generate, cancellation or release modification. EXIT=0.
2. `smoke_win_owner_actor.py` (STRATA_SMOKE_OWNER_SID = current user) → **PASS 15/15**:
   good, full-cap, foreign, missing-final, hold, dirty-drain, late-veto, control-eof,
   foreign-control, malformed-control, stop-after-prepare-io, stop-at-owner-ack,
   control-eof-after-prepare, false-eof, needs-reap. EXIT=0. Real isolated Python owner actor
   process + separate controlled native-shaped child (`cpu_standin.py`, not Strata), authentic
   local pipe/process mechanics and private NTFS sink.
3. `verify_native_msvc_zs.py <cb484 generate.cpp>` → **PASS**
   `PINNED_CB484_GENERATE_CPP_MSVC_ZS_OK exact_output_sha256=747521784386062d6e75eadae7ffef156785f732a2cfb74f224e9f3c0fd69196`
   (matches README patched-LF pin), `no_link_no_exe_no_gpu`. Actual entire modified generate.cpp TU
   passed MSVC /Zs on fl-system with existing cb484 staging build flags/includes/CUDA headers and
   geometry, overlay header in isolated temp dir. Native syntax/semantic compilation only, not a
   loaded kernel witness. EXIT=0.

## Boundaries respected

No code modified. No Strata EXE/service/network/GPU/holdout/weights/Goal/registration changed.
Native and host defaults disabled independently; no HTTP/env override. Receipt observed physical
boundary/code and synthetic byte coverage do **not** establish an independently visible substantive
action in an actual model trace.

## What is left before any owner GO (per README)

1. Science/owner prereg: choose one existing already-eligible public DEV OFF request and
   independently prove exact native-rendered prompt length ≤512 and exact task/oracle/failure
   boundary; no cropping detached 693-ID file. Preserve native A0's full 40000 cap, no HOLD/reuse,
   natural EOS before the cap. Leave frozen A1 gate and protected panels alone.
2. Actual admission and identity: consent only later to exact matching reviewed runnable
   native/host image, trustworthy owner boot/birth/image/trunk/body/GEN/scope and isolated process
   that cannot serve other requests. Production switch and owner issuer remain disabled. Actual
   native accepted-row/visible byte and cold OFF proof plus Windows release/late veto/durable ACK
   remain to be verified on a specifically separately approved one request, not inferred from
   controlled smoke.