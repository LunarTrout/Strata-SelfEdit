# CPU cb484 post-verifier window acceptance (synthetic only; code/mode not changed)

Archive `Strata_cb484_Inert_Post_Verifier_Stage.zip` SHA-256 `a5e84dbaa0d3b6a88519fac107b89b81885a622183235dc46ead549e573332de` VERIFIED match, size 7461 B. cb484 raw `generate.cpp` SHA `af696035…` VERIFIED at `…\strata-astra-cb484-config-only-r01-20261215\source\engine\src\program\generate.cpp`. Extracted to disposable `Strata_cb484_PostVerifier_accept_staging`. Code/mode NOT changed; patch NOT applied to real checkout.

## Synthetic checks — PASS
- **verify_window_splice.py (pinned read-only 4 hunks): `PINNED_APPLY_CHECK_OK hunks=4 normalized_lf_sha256=0b24a888…`** ✓ — checked against the exact cb484 source in memory (no apply); rejects edited base/context per README.
- **test_verified_window.cpp (standalone CPU test, MSVC /std:c++17 /W4 /WX): `VERIFIED_WINDOW_CPU_OK` RUN_EXIT=0** — accepted-prefix replacement bonus truncation reject spec-source identity ordinal EOS/STOP cancel HOLD drain late-veto.

## Verdict
**CPU_STAGE_PASS / LIVE_INFRA_UNARMED.** No full-engine compile/link. `verified_window_splice_enabled=false`; observer hooks have no side effects; mutually exclusive alternative splice against the same cb484 base (NOT an overlay on the serial patch). This draft locates the accepted-output boundary; it is NOT a trusted producer or live capture proof.

## INFRA note (per Vlad + README)
Serial does NOT fit ordinary Fixed: designated config has `drafting=off` but `--spec 6 --spec-min-p 0.7`; its actual engine log contains nonzero accepted drafts + explicit suffix accepted statistics -> disproves serial-only operation of Fixed generally. **Exact saved Fixed Max OFF request→GEN→drafter join remains INFRA.** Even after PASS, need request/GEN binding on terminal/drain, target-token presence check, and late veto before durable ACK. Do not change config for prettier evidence; do not stitch multi-GEN manually. Saved OFF 2d90f4c7 confirms effort=max/max_tokens=4096/serve_sha=a67d163e/finish=stop but stores no exact native GEN/drafter selector/draft counters.

## Constraints honored
GPU/Strata EXE/server/Goal/weights/holdout untouched; no launch; patch not applied to checkout; old V3/WAIT not repeated.