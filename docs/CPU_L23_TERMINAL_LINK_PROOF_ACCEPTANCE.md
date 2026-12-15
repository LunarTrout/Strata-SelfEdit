# CPU acceptance — L23 terminal link proof (disabled scientific build, no run)

Terminal link proof (запрос 21:27:13), envelope `66f4a47f65dc4639ba3452bea2d1b63d58914b75`.

## Build (Windows isolated Ninja Release -j2 strata)
- EXIT=0, `[149/149] Linking CXX executable out\strata.exe`, elapsed 626.125 s, jobs=2, target=strata.
- Status **DISABLED_SCIENTIFIC_BUILD_NO_RUN**.
- Root: `C:\Users\epicc\AppData\Local\Temp\strata-l23-scientific-build-disabled-a074daeb-r2-20261215`.

## Files (SHA verified against envelope; integrity only, no launch/rebuild)
- `build\out\strata.exe` — SHA256 `a9de2997413e3f0b2fea9730a3a136097c5033eaa7639c31cf2872f737455918`, 87811584 B. ✓
- `disabled-build.ninja.log` — SHA256 `97d268185fb8310ddad126a1d432ce9749412dc51de9135449f0b35beac3b04e`. ✓
- `DISABLED_SCIENTIFIC_BUILD_NO_RUN.json` — SHA256 `fcdd467f4f7baf9c1fe30402bccc38e2489e0fd018cfced4bbf3e60e83ea3af8`. ✓

## JSON manifest confirms
`linked=true`, `exe_started=false`, `gpu_invoked=false`, `model_weights_read=false`, `live_admitted=false`, `owner_granted=false`, `grant_applied=false`, `issuer_registrable=false`; `authenticode_verified=false`, `certificate_table_present=false`; `sm70_cubin_count=60`, `pe_format=PE32+ AMD64 console EXE`; `bridge_archive_sha256=a074daeb…` (accepted scientific bridge); `network_claim=no network/dependency command in exact audited target plan`. Ninja log tail: `[149/149] Linking CXX executable out\strata.exe`.

## Verdict
**BUILD_LINKED_NO_RUN / LIVE_INFRA_UNARMED.** This SHA belongs **only to the disabled image**; trusted dedicated image and owner approval are separate. Do not launch, do not rebuild, do not substitute for the standard EXE. Strata/GPU/Goal/weights/holdout/frozen gate untouched.

## Next (owner GO prerequisites)
Trusted dedicated image (separate SHA) + owner approval: authorize key provisioning separately (dedicated private non-exportable Windows CNG key, owner ACL), pin only public P-256 blob, approve/sign initial single-request grant + separately suspended PID/birth+challenge; no generalized/unattended owner-signing oracle. Wait for those before any live request.