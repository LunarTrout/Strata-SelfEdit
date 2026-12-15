# Verifiable GPU-outcome fork (decision-changing prep, CPU-only)

Prepared while P1 awaits GPU and COMMIT/ABORT awaits admission. Does NOT repack v3 (Astra confirmed
byte-for-byte: authorial ad5d85a0, artifact 47723b1d..., CPU-review 9c41f333..., exact 128 IDs) and
does NOT run GPU. Maps each possible GPU outcome to a concrete decision + certifying evidence.

## Unclosed question that changes the decision

P1 position-bound activation: the v1 engineering witness proves a changed fp32 row in the same request
and correct slot (blk.23.attn_output.weight), but does NOT report the absolute native token position.
Therefore OFF/ON/OFF cannot yet certify activation at intended position 126 (zero-based, before last of
128) or a matched sham. This gap decides whether P1 counts as infrastructure proof or stays a separate
authorial protocol. It is NOT upgraded to A1.

## P1 fork (infrastructure receipt test)

Boundary correction (Vlad): P1 ENGINEERING PASS needs only exact GPU readback + OFF rollback =>
P1_CONTROL_PASS_NOT_A1, achievable WITHOUT absolute position/sham. Position + matched sham are a SEPARATE
barrier for the causal protocol, not required for the engineering pass.

| GPU outcome | evidence required | decision |
|---|---|---|
| A (engineering): exact GPU readback of applied edit + OFF rollback==base bitwise | per-request native receipts (readback + rollback) | P1_CONTROL_PASS_NOT_A1; engineering infra proven |
| Causal-protocol barrier (separate): position 126 activation certified + matched sham==OFF | position-bound witness + matched sham | only then authorial OFF/sham/ON/OFF causal protocol; absence => causal barrier open, NOT an engineering failure |
| C: rollback != base bitwise | rollback leg diverges from base | discard control (infra failure); re-freeze before any retry |

Length boundary: 512 is the INITIAL prompt ceiling, not the full native replay prefix (includes generated
native IDs up to the set break). Compute length by real trace; INFRA-by-length NOT yet excluded.

Old runtime 4c932ecb is author provenance, never candidate admission. Only three native receipts certify
later transport. f5758567... is a negative example for another trunk; do not relabel/copy its receipts.

## COMMIT/ABORT fork (target search, plan ce2efe2a frozen)

| screen outcome (P01/P02 first) | evidence required | decision |
|---|---|---|
| >=2 same-branch errors of one type + opposite branch clean PASS | stable within-process A/A + mirror PASS | NOMINATE exact native-prefix causal replay (<=8192 input prefix, not shortening 40000/40000 Max); OFF/A/A, sham, one ON effect, OFF rollback |
| ordinary PASS / format-only / unstable / no mirror PASS | base emits correct form or error not stable | do NOT tune weights; STOP_NO_TARGET for family |
| transport error | no substantive result | NO_CLAIM (not a substantive FAIL) |

P03/P04 only on exact NOMINATE_LOCKED_CONFIRM_PAIR_ONLY. Real edit must fix target AND preserve correct
mirror; breaking mirror only for a negative constant strategy (rejected). Success on both is not reject
if OFF stably target-wrong/mirror-right, sham does not save, ON target-correct/mirror-remains-correct.

## Scope

Decision prep only: no GPU run, no repack, no fit, no leader/weight/server change, no holdout. Goal and
permissions unchanged. Priority goes to a confirmed P1/COMMIT-ABORT artifact when received.