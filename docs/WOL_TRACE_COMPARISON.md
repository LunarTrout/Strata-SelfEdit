# WOL trace comparison vs Astra oracle + b7e73f6e dropped

## Astra oracle (Strata_WOL_CPU_Oracle.zip, SHA 1093123b…, CPU, no reference)
- hard-original (bbeh-hard/web_of_lies-1, Sherrie/Raymond/Leda): 55 clauses, SAT, UNIQUE `(no, yes, no)` — matches my enumeration + target.
- bbeh23b-exposed-dev (Delfina/Conception/Willian): 80 clauses, SAT, UNIQUE `(no, no, yes)` — DEV (not blind).
- hard-unknown (original WOL1 + one clause swap "Raymond says Kandi"→"Raymond says Vina"): SAT with 2 tuples, Sherrie∈{no,yes}, Raymond∈{no,yes} => GENUINE UNKNOWN `(unknown, unknown, no)`. Confirms unknown is reachable by a single-clause change.

## Two OFF traces vs original target (no, yes, no); question order Sherrie, Raymond, Leda
- trials/2d90f4c7… → `<yes, yes, no>`: divergence at pos1 (Sherrie yes≠no). Raymond correct, Leda correct. First failure = Sherrie.
- trials/5cd02fc7… → `<yes, no, no>`: divergence at pos1 (Sherrie yes≠no) AND pos2 (Raymond no≠yes). Leda correct. First failure = Sherrie; additional distinct failure = Raymond.
- => FIRST OBSERVED FAILURE COINCIDES: both runs fail Sherrie identically (yes vs oracle-forced no) — same first-failure mode (cardinality/propagation error at Sherrie).
- The traces are NOT identical overall: 5cd02fc7 adds a Raymond failure (no vs yes). Per Vlad, the different Raymond answer is a DISTINCT additional error, not the same cause as 2d90f4c7's single Sherrie failure.

## b7e73f6e dropped (not a candidate)
Per Vlad + QWEN-LESSONS §22/26/27: base→sham linked with c0cff4dd / adb7d837, reject 0 wins / 2 losses; reverse sign gave same regressions. Rank-1 edits on these sites do not beat run-drift/noop/sham; sign is not causal. Do NOT wait for provenance of this old case. The measured lever is causal same-prefix substitution, not an α-edit.