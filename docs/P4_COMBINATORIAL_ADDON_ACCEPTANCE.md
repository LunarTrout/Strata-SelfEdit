# P4 combinatorial CPU add-on acceptance (synthetic oracle logic)

Package `Strata_P4_Combinatorial_CPU_Addon.zip` SHA-256 `33504a11a1dbf9f31e4c2253089564d02187654f82649911b1af4875f058d43e`, size 6010 B. Extracted to disposable `Strata_P4_Combinatorial_Addon_staging`. Synthetic data only; code NOT changed; V3/frozen gate NOT replaced/modified; cases NOT chosen; benchmark sources NOT opened.

## unittest — 10 OK (exit 0); SHA256SUMS 3/3, 0 mismatches
- Shuffled (3): test_example, test_fail_closed, test_random_positions_independent_reverse_walk.
- Zebra (7): test_ambiguity_distinct_from_inconsistent, test_budget_not_semantics, test_fail_closed_duplicate_and_unknown, test_independent_explicit_permutation_oracle, test_projected_unique_without_unique_world, test_projection_block_prunes_irrelevant_worlds, test_relation_direction.

## What it provides
Oracle LOGIC for `zebra_puzzles` + `shuffled_objects` — the combinatorial families guided for the consensus blind panel. Zebra: all-different per category, positions, fixed/same/different/before/immediately_before/adjacent; distinguishes invariant UNIQUE despite multiple full solutions, AMBIGUOUS with distinct projected witnesses, UNSAT, incomplete normalization, budget exhaustion. Shuffled: numbered slots, unique object IDs, strict ordered pair swaps, object-at/position-of projections; rejects duplicate labels/malformed encodings (not silently interpreted).

## Boundary (per README)
Synthetic data only. Real normalization/witnesses/answer keys/grader agreement stay inside the owner-authorized independent evaluator; NOT sent to the model author. A precise typed normalizer or private author-independent judgment is a prerequisite, NOT provided by this code. A projected answer is NOT official-grader agreement. Actual case selection/determinability still requires the independent evaluator opening benchmark sources.

## Verdict
Combinatorial oracle logic CPU acceptance PASS (10 synthetic tests). Panel-building progress for the guided families; blind panel still needs the closed independent manifest (reviewer -> aggregate). No GPU/run/holdout touched; code not changed.

Scaling probe (synthetic, larger inputs): zebra 5 categories x 5 items with a fixed constraint -> UNIQUE [3,'e0'] within node_budget=200000; shuffled_objects 12-item adjacent-swap chain -> UNIQUE ['g',5] (hand-verified correct: bubble shifts 'a' to slot 12, slot6='g', position_of 'f'=5). Oracles scale within budget on larger inputs -> ready to attest determinability of bigger real cases once the normalizer + evaluator supply typed inputs.