# A1 budget-causality authorial choice

After P1: A0 binding ready only offline (hardened native stage 5d13d930, Python R03 71/71 with real
Swift tokenizer; no real receipt/admission yet). Ordinary Fixed at explicitly requested 40k/40k actually
limits reasoning to 30k (10k reserved for answer; recovery included) — proven by config+source, not run.

## Authorial choice: which variant answers causality

- Variant (1) HONEST EQUAL 40k total / 30k actual reasoning WITH reserve -> THIS answers the causality
  question exactly. Equal effective budget across base/candidate legs isolates the edit's effect (not a
  budget artifact). This is the comparative A1 measurement.
- Variant (2) SEPARATE DIAGNOSTICS with real 40k/40k, zero reserve guarantee, NO_CLAIM on exhaustion or
  recovery -> diagnostic only; its result will NOT become comparative A1 (NO_CLAIM on exhaustion/recovery
  means it does not yield stable comparable outcomes; it measures budget behavior, not edit effect).

## What to measure

- Variant (1): edit effect on target/mirror at equal 40k total / 30k reasoning (same reserve), strict
  grader, fresh legs on matched runtime; gained/lost/retained per case ID; finish/length/invalid counted
  separately from correctness.
- Variant (2): whether 40k/40k exhausts the reserve or triggers recovery (NO_CLAIM); diagnostic signal
  only, never a comparative score.

## When to refuse

- Refuse comparative A1 if budget is not equal across legs, or reasoning cap differs between base and
  candidate (must be same 30k), or recovery triggers mid-comparison (contaminates).
- Variant (2) exhaustion/recovery => NO_CLAIM, not a FAIL and not a comparative result.
- Do NOT silently reduce budget; do NOT change ce2efe2a/settings; do NOT launch model/server/holdout
  beyond this chat session. Astras check the seam; do not duplicate their code.

Goal unchanged. No receipt/admission yet => no GPU run; this is an authorial fixation only.