# P4 combinatorial normalizer interface spec (prerequisite for consensus/evaluator)

The combinatorial oracles (`zebra`, `shuffled_objects`) are verified (10 PASS, `4edafaa`) but accept TYPED normalized inputs; they do NOT parse benchmark free-text (README: "No free-text semantics, benchmark parsing"). The prerequisite gap = a precise typed normalizer (or private author-independent judgment) converting real BBEH cases -> oracle inputs. The author (Pi) CANNOT implement it without opening real blind cases (prohibited); the consensus/evaluator must provide it. This spec clarifies the contract.

## zebra(categories, constraints, query, complete=True)
- `categories`: {category_name: [labels]} (all-different per category).
- `constraints`: list of {kind: fixed|same|different|before|immediately_before|adjacent, a:[cat,label], b:[cat,label]} or {kind:fixed, a:[cat,label], slot:int}.
- `query`: list of {kind:slot, ref:[cat,label]} | {kind:occupant, category, slot} | {kind:fixed, a:[cat,label], slot}.
- Output: UNIQUE(answer) / AMBIGUOUS(witnesses) / UNSAT / UNKNOWN_BUDGET / UNKNOWN_INCOMPLETE; ValueError on duplicate labels, unknown relation kind, duplicate query refs, non-int slot.

## shuffled_objects(initial, swaps, query, complete=True)
- `initial`: [object_ids] (unique labels).
- `swaps`: list of [slot_a, slot_b] (1-based ordered pairs; reuse of same valid pair allowed).
- `query`: list of {kind:object_at, slot:int} | {kind:position_of, object:id}.
- Output: UNIQUE(answer) / UNKNOWN_INCOMPLETE; ValueError on duplicate labels, out-of-range/malformed slots.

## Normalizer obligations
Preserve source semantics (explicit repeated-entity meaning; no accidental dedup); `complete=True` is an explicit normalization-completeness statement, not a proof; a projected answer is NOT official-grader agreement (evaluator verifies grader agreement separately inside its authorized boundary). Fulfilling this contract lets consensus use the ready oracles to attest determinability of >=6 primary unseen cases across >=2 families for the blind panel. No GPU/run/holdout; author supplies no answers.