# First ANSWER-field failure vs first REASONING failure (Qwen next, per 00_READ_FIRST.md)

Oracle: hard-original unique (no,yes,no); bbeh23b exposed-dev unique (no,no,yes) DEV. Question order Sherrie,Raymond,Leda.

## Trace 2d90f4c7 `<yes,yes,no>`
- First ANSWER-field failure: position 1 = Sherrie (yes vs oracle no). Raymond/Leda correct.
- First verifiable REASONING failure: Kandi step — "Orin/Melinda: exactly one true" contradicts Orin<->Melinda equality (count must be in {0,2}). BUT downstream conclusion Kandi=true is CORRECT (Willian=T forces total in {1,3} => Kandi true regardless). Harmless here.
- The Sherrie answer failure comes from a SEPARATE later reasoning error: Sherrie step sums Vina(true)+exactly-one({Mike,Oswin}) as "exactly one" (count 2 treated as 1) => Sherrie yes (wrong).

## Trace 5cd02fc7 `<yes,no,no>`
- First ANSWER-field failure: position 1 = Sherrie (yes vs no); position 2 = Raymond (no vs yes). 
- First verifiable REASONING failure: SAME Kandi-step equality error (Orin/Melinda not collapsed), but here it flips the outcome: total counted as 2 => Kandi lies => Raymond no (wrong) => cascades Vina=no => Sherrie count=1 => Sherrie yes.

## Difference in actual statements
Both traces make the identical statement-level error at Kandi (mutual pair Orin<->Melinda treated as contributing exactly 1 instead of in {0,2}). The difference is downstream relevance: trace1's Kandi error is harmless (asked values don't depend on that count), trace2's flips Raymond. Trace1's Sherrie answer failure has a DIFFERENT cause (Vina-not-added at Sherrie step), so same wrong final element != same first reasoning cause (confirms Vlad).

## ONE falsifiable author hypothesis (statement-level; NOT attributed to L23 — no exact token IDs; no dose/held-out authoring)
H: In web_of_lies multi-hop chains the first verifiable reasoning failure is non-collapse of mutual-equality pairs (X<->Y) into count in {0,2} before summing with the rest; an asked value is wrong only when it depends on that count (trace2 Kandi->Raymond), and correct otherwise (trace1). Falsifiable: refuted if any trace that gets an asked value wrong does NOT make this equality-collapse error at the outcome-determining step, or if the oracle shows asked values independent of such counts. NO_TARGET not selected — the failure mode is present in both traces.

## Multi-trace test REFINES the hypothesis (5 more wol1 runs vs oracle no,yes,no)
- 032d80cd: CORRECT (no,yes,no) — collapses total=2 correctly (Vina+exactly-one Mike/Oswin = 2).
- 32df6473: CORRECT — counts exactly two => Sherrie no.
- 49d4c682: Leda wrong (yes vs no); Sherrie/Raymond correct.
- 6f21cbd7: Sherrie wrong (yes) via count error.
- 731ae248: premature unknown (Mandy undetermined path).
=> Equality-collapse is NOT a universal deterministic bug; cardinality propagation is VARIABLE across runs (some collapse correctly, failures are heterogeneous: count error / wrong Leda / premature unknown). REFINED hypothesis: the failure mode is unreliable multi-hop propagation (run-dependent), not a single equality-collapse error. This weakens attributing any one trace's error to a fixed mechanism and reinforces: without exact token IDs + admitted capture, do not author a dose/edit against held-out.

## Reliability quantification (12 bbeh-hard wol1 runs vs oracle no,yes,no)
CORRECT=3 (25%): 032d80cd, 32df6473, 442c4129. WRONG=6: 49d4c682(no,yes,yes), 6f21cbd7(yes,yes,no), 2f893357(no,no,yes), 3aaca692(yes,no,yes), 85e05d4c(no,no,yes), 9225976e(no,yes,yes). UNKNOWN=3: 731ae248(unknown x3), 0e605546(unknown,unknown,no), 3a1dbbdc(no,yes,unknown).
=> Oracle answer achieved in only 25% of runs; failures heterogeneous (wrong tuples + premature unknown). Quantitatively confirms unreliable propagation, not a single deterministic bug. wol1 is a genuinely hard, high-variance case.

## Failure-position distribution (which asked value is least reliable, 12 runs)
Not-correct count per position: Leda(pos3)=7/12, Raymond(pos2)=5/12, Sherrie(pos1)=4/12. => LEDA is the least reliable asked value (its chain Jerry->Rashida/Sanket/Olympia is the weakest propagation path). An edit meant to stabilize propagation must target Leda's chain most; this refines target selection (still statement-level; no L23 attribution without token IDs).

## Yes-instead-of-no class check (Vlad: 5 explicit yes-vs-no)
- 6f21cbd7 (Sherrie=yes): first divergence at **cardinality summation** — Vina(true)+Mike/Oswin(exactly one) counted as "exactly one"(1) instead of 2 -> Sherrie statement true -> yes. This is the equality-collapse/cardinality pattern.
- 032d80cd (correct): sums to 2 correctly -> Sherrie no.
=> Even Sherrie's cardinality sum is VARIABLE across runs (1 vs 2); no deterministic target. Reinforces unreliable propagation; consistent with Vlad: do not choose edit by frequency, Leda diagnostic not target, no single mechanism.