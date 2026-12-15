# P1 position-bound certification protocol (closes the outcome A/B gap)

Defines the evidence that resolves the open P1 question: whether the single-slot edit activates at the
intended native position 126 (zero-based, before last of 128) with a matched sham. This sharpens the
fork's outcome A vs B boundary into a certifiable criterion. CPU prep only; no GPU run, no repack of v3
(Astra confirmed byte-for-byte), no fit, no leader/weight/server change, no holdout.

## Evidence required to certify position-126 activation (outcome A)

The witness must report, for the SAME request:
1. The absolute native token position of the changed fp32 row == 126 (not just "a row changed").
2. Matched sham at the same position: sham effect == OFF bitwise (no effect at 126).
3. ON effect != OFF at position 126 with actual execution (rank1 intervention on
   blk.23.attn_output.weight, live_rank 4, prefill+decode capture supported per diagnostic_points).
4. Rollback leg == base bitwise (reversibility).
5. Request-bound receipt: applied==candidate id on the same request; three native receipts for transport.

If all five hold => outcome A: infra PASS; proceed to separate authorial OFF/sham/ON/OFF with
position-bound evidence (NOT A1, not capability claim).

## If any element fails (outcome B / C)

- Witness lacks absolute position, or sham != OFF, or ON == OFF at 126 => INFRA_CAPTURE_BLOCKED; do NOT
  upgrade the v1 engineering witness (it proves a changed row + correct slot but not absolute position);
  keep the separate authorial protocol; no A1 claim.
- Rollback != base bitwise => discard control (infra failure); re-freeze before retry.

## Boundary note

Site viability (geometry engine-supported) does NOT certify position activation. Old runtime 4c932ecb is
author provenance, never candidate admission. f5758567... is a negative example for another trunk. Only
the three native receipts certify later transport. This control is infrastructure, not A1/A2 progression.