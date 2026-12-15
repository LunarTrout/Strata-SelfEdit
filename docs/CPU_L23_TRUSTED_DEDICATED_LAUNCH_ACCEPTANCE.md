# CPU acceptance — L23 trusted dedicated owner launch (staged)

Task: `RSI_Астры_Доверенный_Запуск_Сборка_20261215.md` (SHA `59fd33e9a0d525c5f41d2b6db4a8c1fa36bc532c049f6c88f4b4eeeb2c0da1ce`); Итог-конверт `7a131ee3ff5a4436ac30d893c13b2553ddfe4801`.

## Artifacts (SHA verified)
- `Strata_L23_Trusted_Dedicated_Launch_Staged.zip` — SHA256 `97203fe4c2518dbfe4e639d6f7dee336eecb968959e46529eb6db961b78a4b0a`, 107821 B.
- Runner `Strata_L23_Build_Identity_Dry_Run.zip` — SHA256 `08b0e79bafb79b65f5e97385158e22ff76daad3d30c4eaa425b7dd9004945232` (dry-run, NOT a build).

## Pi verification (integrity only; no test re-run)
Extracted to disposable dir `C:\Users\epicc\Strata_L23_TrustedLaunch_accept_staging`. `MANIFEST.sha256` integrity **13/13 match** (bad=0). Nested `scientific/Strata_L23_Scientific_Owner_Bridge_Staged.zip` = `a074daebb5124a5025af314e9ad55264dd71944e51677f93cbb37806f42eaa22` — matches the already-accepted scientific bridge. Declared results present: `WINDOWS_CPU_RESULT.txt` **10 PASS**, `MSVC_ZS_RESULT.txt` **4 /Zs PASS**. Test suite NOT re-run (Astra independently verified; Vlad: do not repeat past CPU runs / nested tests).

## Declared checks (BUILD_NEXT.md)
Windows real CPU mechanics, **not** real owner admission or an admitted Strata image. Verified: isolated suspended process; limited inheritance of private handles (explicit attribute list = standard pipe + two dedicated owner capability directions); retained image/path/FileID + PID/birth correlation; ordinary stdout is not a capability; cross-child/challenge replay differs; durable nonce/one-resume/STOP/ACK recovery; production keeper denies unbound/fixture ACK. STOP after the one-resume CAS may permit a child to start but still denies authoritative ACK. Native MSVC syntax-only 4 exact TU checks, no Strata launch, no weights/GPU. Patches/header are **linkable candidates, not linked results**. Model branch hard disabled until a separate reviewed trusted launch image + independent link/build manifest.

## Verdict
**PASS_STAGE / LIVE_INFRA_UNARMED.** Key/real signatures, actual mapped image, tokens and Strata are NOT admitted. The actual Windows compile+link disabled scientific image is being produced by Astra in a disposable tree — do not restart it. Do not launch EXE/GPU; do not change server, Goal, weights, holdout or frozen gate.

## Next (owner GO prerequisites)
Guardian + signer must provision actual external owner proof; integrate verified real child stdout pump/release with the scientific receipt reader and keeper (CPU route proves mechanics only); verify immutable loaded-image and model/geometry pins. A source-only configured/Python fixture or an independent disabled PE is **not** real admitted capture. First owner request only after exact scoped build + trusted launcher and agreed boundary of one DEV admission.