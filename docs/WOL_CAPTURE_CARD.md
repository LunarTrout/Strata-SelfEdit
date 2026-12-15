# Capture card: trace 2d90f4c7, pre-error position before Sherrie "1+1->1"

## Trace identity
- trial_id dir: 2d90f4c795693fec6b60c537; case `web_of_lies-1` (bbeh-hard); phase=base; adapter_proof=["off"]; cached=false. Source: trials/2d90f4c7…/{state.json,result.json,web_of_lies-1.base.json}.

## Error (recorded in reasoning text)
Sherrie step: "Vina true. Mike/Oswin: exactly one true. So exactly one of Vina, Mike, Oswin true -> Sherrie's statement true. Sherrie = yes." The summation 1+1 is recorded as 1 ("1+1->1"). Correct: Vina=T and exactly-one-of-{Mike,Oswin}=T => count=2 => "exactly one" FALSE => Sherrie=no (oracle hard-original unique no,yes,no).

## Natural pre-error position (textual)
Prefix = prompt + reasoning up to "...Exactly one of Mike, Oswin true." (state: Vina=T established, Mike/Oswin pair resolved to exactly-one). The very next step is the wrong summation. Target action at this position: Sherrie verdict `no` (correct) vs observed `yes`.

## Verifiable statement (numbers authored by Qwen)
count({Vina,Mike,Oswin}) = Vina(1) + exactly_one({Mike,Oswin})(1) = 2; Sherrie asserts count==1 => false => Sherrie lies => no.

## Controls
- Opposite control: if Vina were false, count=1 => "exactly one" true => Sherrie=yes. Shows the count (not the label) drives the verdict.
- Dev-unknown control: Astra oracle hard-unknown.json (single-clause swap "Raymond says Kandi"->"Raymond says Vina") yields Sherrie in {no,yes} = genuine unknown (DEV, not blind).

## MISSING artifact (stated exactly; no local-tokenizer substitution)
The native prefix token IDs for this trace are NOT present in any saved artifact: base.json stores text `content`/`reasoning` only; state.json/result.json store metadata only; no `.tokens`/prefix file in the trial dir. The exact rendered prompt+reasoning prefix up to the pre-error position exists as TEXT but not as native IDs. Missing = the native tokenization of trace 2d90f4c7's prefix (prompt+reasoning tokens) required by Strata_Exact_L23_QSA_OFF_Staging.zip for a point OFF-capture. Without it, no exact native prefix/position can be supplied; do not fabricate IDs.

## Note on 5cd02fc7
Per Vlad: its identical final Sherrie=yes is NOT proof of the same first cause — its first error is at the Kandi step (Orin=Melinda equality), not Sherrie. This card targets only 2d90f4c7's Sherrie-step error.

## Candidate native prefix artifact (provenance unconfirmed)
`t-wol1.tokens` (SelfEditMCP root, 3290B) holds native-looking comma-separated IDs (incl 9405=yes). BUT provenance is unconfirmed (no references in trials/manifests/harness) and it is not tied to trace 2d90f4c7's exact consumed uint32-LE IDs. => NOT usable as the capture prefix without a native-provenance confirmation; the missing-artifact conclusion stands (no local-tokenizer substitution).