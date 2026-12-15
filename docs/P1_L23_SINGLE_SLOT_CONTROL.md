# P1 temporary single-slot L23 weight-space control (authorial prep)

Technical infrastructure proof of a reversible single-slot edit bound to the ACTUAL current Swift IQ3
trunk. Does NOT count as A1. Astra writes the Python/native kit; this fixes the authorial spec.

## Binding to the real trunk (proven launch/runtime, not alias)

- runtime_sha256 = 4c932ecbc590ef85b05c5b53940f6cfff1bd4cb1c9fe29e4063be52c686159c8 (live Fixed, from
  /v1/status; matches CPU-verify plan runtime).
- trunk = Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-strata-trunk.gguf, trunk_sha256 =
  8443EBA86DA6875F71AA6CFCE258F57292F3CD89EB5FC9F57A535DB86C42A0B7 (leader.json + boot log +
  docs/runtime_manifest.json gguf_baseline). The alias qwen4-35b-a3b-q4km is NOT weight-byte proof.
- Do NOT reuse f5758567 (adapter from a different trunk). No numeric change applied on the live model;
  full build separate; no hidden launch, leader publication, fit, holdout, restart.

## Control design (single slot, L23)

- Site: layer 23 factored slot `23:attn_output` (kind=qsa, output_dim 2048, input_dim 4096) per
  engine_info. One temporary rank-r factor added as W_eff = W + ΔW in the projection during native
  execution (prefill + spec verify/decode), not an external string insertion.
- Parent: off/base (A0). The control is reversible: global off returns base bitwise.
- Target position: a zero-based prefill position before the last prompt token (engine constraint).

## Metadata to include in the kit

runtime_sha256; trunk_sha256; layer=23; site=attn_output(qsa); slot rank r; factor_bytes_sha256;
parent=off; applied_receipt binding (request_id + X-Strata-Adapter applied==candidate on SAME request);
rollback target (off -> base bitwise); author version b79c5d0; plan_sha256 (ce2efe2a...); pack_source_sha256.

## Sign of verifiable OFF -> ON -> OFF (within one resident process)

1. OFF leg: base logits recorded (no edit).
2. ON leg: ΔW applied at L23 slot; request-bound receipt shows applied==candidate id on the same
   request; actual probe execution at the target position (not just logit drift); logits differ from
   OFF at the targeted site/position.
3. OFF (rollback) leg: returns BITWISE to base (off == base), confirming reversibility.
4. Sham control: own row of the same site == OFF bitwise (no effect) — distinguishes real edit from
   distribution shift.

Verifiable sign = {base == rollback bitwise} AND {ON != base at target with actual execution} AND
{sham == base}. If rollback != base bitwise, or sham == ON, or only logits change without execution =>
infrastructure failure (INFRA_CAPTURE_BLOCKED), not an effect. This control proves the reversible
single-slot mechanism on the real trunk; it is not a capability result and not A1.