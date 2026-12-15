# Exact L23 QSA OFF-capture status (ties to capture card)

Source: `StrataExactL23QsaOff_staging_20261215` (`Strata_Exact_L23_QSA_OFF_Staging.zip`). Unregistered staging source patch on cb484-config-only-r01; no live install/GPU/adapter application/scoring.

## CPU verification (Astra witness)
verify-offline.log ends `EXACT_L23_QSA_OFF_CPU_CONTRACT_OK checks=33` — apply --check + offline TU compile + CPU contract checks (CUDA_VISIBLE_DEVICES=-1) pass. Flight::observe transition exercised with injected row vectors; does NOT establish device readback/runtime/scheduler safety.

## Input requirement (matches capture card missing artifact)
Native seam anchors an absolute row strictly before the last prompt ID and binds a "plan prefix digest of exact consumed uint32-LE IDs through row." => the capture REQUIRES exact native token IDs of the prefix. This is exactly the artifact MISSING from trace 2d90f4c7 (base.json=text only; no .tokens). So the capture card cannot supply a live prefix until a native tokenization artifact exists; no local-tokenizer substitution.

## Negative control confirmed
README: "The old local b7e73f6e output is not reusable evidence: adb7d837 was rejected (0/2)." Matches Vlad — b7e73f6e/c0cff4dd/adb7d837 are negative controls, not candidates.

## Before any approved run
Connect disabled take_registered_owner_plan() to owner-private one-use acquisition + private sink; bind native process/start/boot/trunk + exact GEN/run identities; build/link matched image; test one short isolated cold request; verify/retain row receipt. Owner approval required; not done here.

## Tool status (pack_verified.py witness)
`compile_verified_unregistered_not_live`, `prior_probe_eligible=False`. Source SHA pins: generate.cpp `af696035…`, projection_diagnostic.cu `d99e32b2…`, prefill.cpp `be3e8734…`, layer.cpp untouched `2004304a…`. Requires donor GDN prefill seed (StrataDonorGdnPrefill_staging) for the GEN lifecycle diff + owner plan connection for live. Confirms: compile-ready, not live; live needs owner approval + native-provenance prefix.