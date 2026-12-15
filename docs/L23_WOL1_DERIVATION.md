# WOL-1 first-answer derivation + genuine-unknown contrast (CPU analysis, no GPU)

## Determinable first answer: Sherrie = no (verifiable chain)
WOL-1 (Osborne/Meredith variant). Asked: Sherrie, Raymond, Leda. Target `no, yes, no`.
- Mike: "Oswin lies"; Oswin: "Mike lies" -> Mike,Oswin opposite -> EXACTLY ONE of {Mike,Oswin} true (both consistent cases give count 1).
- Vina: "Raymond tells the truth" -> Vina ≡ Raymond.
- Raymond = yes (target) -> Vina = true.
- Sherrie: "exactly one of {Vina, Mike, Oswin}" -> count = Vina(1) + 1 = 2 -> statement FALSE -> Sherrie lies -> **no**. ✓ matches target.
Wrong trace 2d90f4c7 (`<yes,yes,no>`) said Sherrie=yes WHILE Raymond=yes -> internal inconsistency = propagation failure (did not apply Raymond->Vina->count). Low-effort run `<unknown,yes,no>` marked Sherrie unknown -> also wrong (Sherrie IS determinable).

## Contrast where unknown is genuinely correct
Structural: if Raymond were UNDETERMINABLE (no anchor), then Vina undeterminable -> count undeterminable -> Sherrie = **unknown** (genuinely correct). WOL-1's actual asked three are all determinable; WOL0 is yes/no-only. Neither provides genuine-unknown protection (per Vlad: WOL0 without unknown is not such protection). A real contrast needs an instance with an undeterminable asked answer.

## Does the proposed mechanism distinguish them?
Mechanism: rank-1 L23 attn_output edit amplifying cardinality-propagation.
- Determinable (Sherrie): amplification should resolve no (fix propagation failure). GOOD.
- Genuine-unknown: amplification must NOT force a definite answer; Sherrie must stay unknown. RISK: amplifying propagation can force definite answers in underdetermined cases (regression).
The distinction is EMPIRICAL and requires direction/alpha -> BLOCKED on valid origin for y (no provenanced activations; cannot invent coordinate). 

Conclusion: derivation verifiable; contrast identified structurally; empirical distinction test pending valid origin for y. BLOCKED stands for direction/alpha. Goal/service/weights/holdout untouched; no GPU calls.