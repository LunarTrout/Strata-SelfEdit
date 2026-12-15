# WOL old-trace causal contrast (statement-level; authorship of numbers = Qwen)

Correction acknowledged (Vlad): same wrong FINAL element (Sherrie=yes in both) is NOT the same first reasoning error. The two traces diverge at different steps.

## First-error localization
- Trace1 2d90f4c7 `<yes,yes,no>`: first error at the SHERRIE step. Vina=true (correct, since Raymond/Kandi yes) but the model sums "exactly one of {Mike,Oswin}" + Vina as "exactly one of {Vina,Mike,Oswin}" (count 2 treated as 1) -> Sherrie yes (oracle forces no). Raymond/Vina/Kandi correct.
- Trace2 5cd02fc7 `<yes,no,no>`: first error at the KANDI step. Orin<->Melinda equality not enforced; model counts {Willian,Orin,Melinda}=2 instead of the correct set {1,3} -> Kandi lies -> Raymond no (oracle yes) -> cascades Vina=no -> Sherrie count=1 -> Sherrie yes.

## ONE reproducible causal contrast (Kandi/Raymond step)
Statements: Orin says Melinda true; Melinda says Orin true => Orin = Melinda => count(Orin,Melinda) in {0,2}. Willian = true (derived). Kandi: "all three of {Willian,Orin,Melinda} OR only one."
- Correct sum: total = 1 + {0,2} = {1,3} -> "only one"(1) or "all three"(3) -> Kandi TRUE -> Raymond yes (oracle confirms).
- Trace2 wrong sum: treats Orin/Melinda as contributing exactly 1 -> total = 2 -> neither branch -> Kandi LIES -> Raymond no.
Causal lever: enforcing the Orin=Melinda equality before summing flips Kandi lies->true and Raymond no->yes. Reproducible via the Astra oracle (hard-original unique no,yes,no); statement-level, no native token IDs invented (none admitted for these old traces).

Numbers authored by Qwen: counts {0,2}, {1,3}, totals 1/2/3; equality Orin=Melinda. This is a DEV contrast on already-revealed traces, not blind, not a capability result.