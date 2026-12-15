# Leda chain analysis (Vlad task: first verifiable divergence; saved traces only, no run/edit)

## Chain statements (bbeh-hard/web_of_lies-1)
- Leda says Jerry lies -> Leda = ¬Jerry.
- Olympia says Sanket lies; Sanket says Olympia lies -> Olympia, Sanket OPPOSITE -> exactly one true.
- Jerry says exactly one of {Rashida, Sanket, Olympia} tells truth -> Jerry = (count==1).
- Rashida says exactly-two-or-none of {Andree, Orla, Millicent}.
- Oracle Leda=no => Jerry=true => count{Rashida,Sanket,Olympia}=1 => (Olympia/Sanket give 1) => Rashida=false.

## First verifiable divergence per run
- CORRECT 032d80cd: Olympia/Sanket opposite OK; Rashida=false OK -> total=1 -> Jerry true -> Leda no. ✓
- CORRECT 32df6473: same two sub-steps correct -> Jerry true -> Leda no. ✓
- CORRECT 442c4129: Leda false (no). ✓
- LEDA-WRONG 49d4c682: diverges at **Rashida evaluation** — concludes Rashida=true (should be false) -> count=2 -> Jerry false -> Leda yes. ✗
- LEDA-WRONG 9225976e: diverges at **Olympia/Sanket relation** — treats them as same-value ("both true or both false") instead of opposite/exactly-one -> Jerry false -> Leda yes. ✗
- 3a1dbbdc (Leda unknown): premature-unknown failure mode, kept separate (not an explicit miss).

## Conclusion (per Vlad's rule)
The two explicit Leda-misses have DIFFERENT first divergences (Rashida-evaluation vs Olympia/Sanket-collapse). => **Leda stays DIAGNOSTIC, not the edit target.** There is no single deterministic Leda bug; correct runs require BOTH sub-steps right, and each miss fails at a different sub-step. This reinforces unreliable multi-hop propagation (run-dependent), consistent with the 25%-correct reliability. No weight edit chosen by frequency; statement-level only; no L23 attribution without token IDs.