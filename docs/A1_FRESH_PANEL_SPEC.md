# A1 fresh-panel specification (held-out acceptance prep)

Purpose: A1 acceptance = independent improvement on FRESH held-out tasks at equal actual budget, no degradation. Source must be known public benchmark cases the editor has not seen (AGENTS.md: no synthetic). Editor saw only bbeh-hard's 7 cases; `bench/bbeh23.json` (instances `-0`) and `bench/bbeh23b.json` (instances `-1`) are held-out.

## Proposed panel (dev screening first, then blind)
- PANEL SIZE REQUIREMENT (corrected per frozen gate + BLIND_PANEL_SIZING.md c1ee96f): the blind phase needs >=2 gaining families AND exact_discordance p<=0.05, which requires >=6 gaining primary cases at 0 losses (exact_discordance(2,0)=0.5>0.05). The earlier 2-primary proposal CANNOT pass the blind gate. Primary panel must carry >=6 held-out cases across >=2 families (+ guard); each tolerated loss adds ~2 more gains.
- Primary family 1 (hypothesis target, multi-hop propagation): `bbeh23b/web_of_lies-1` (fresh instance of the wol task). Identified: target `no,no,yes` for Delfina/Conception/Willian. Partial trace: Willian↔¬Jim↔¬Jaymie↔¬Conception (asked triple interlinked); full determinability needs robust enumeration of ~70 statements → delegated to consensus/Astras (complex code).
- Primary family 2 (breadth, logical/determinable): `bbeh23/dyck_languages-0` — VERIFIED determinable by stack simulation: target=11 (Thought 11 drops a `[`; correct stack `[ < [ ({` vs shown `[ < ( {`). `bbeh23b/dyck_languages-1` ALSO verified determinable (held-out -1 instance): first mistake at Thought 16 — input `>` treated as opener (pushed) instead of closer (pop `<`); correct stack after bracket 13 = `( ( < { [ [ { [ [ ( [ <`, claimed `( … < < >`. Matches oracle=16. => family 2 has BOTH held-out instances (-0, -1) determinable.
- Additional primary cases (to reach >=6 across >=2 families): draw further held-out bbeh23/bbeh23b instances the editor has NOT seen (no synthetic); each must have verified determinability before inclusion. Candidate families beyond wol/dyck to be selected by consensus/Astras with oracle verification.
- Guard (protected regression, separate STOP): `bbeh23/word_sorting-0`.
- Budget: equal actual Max — configured_total=40000, effective_reason=30000, answer_reserve=10000; immutable official grader; `fresh_replay=true` (no baseline cache).

## Decision rule (matches `Strata-L23-A1-offline-evaluation/a1_l23_check.py`)
- dev phase: screening only (`max_two_sided_p=None`); positive = guards_ok AND net_wins ≥ min_net_wins AND losses ≤ max_losses AND gain_families ≥ min_gain_families.
- blind phase: needs ≥2 gaining families + frozen significance threshold (0 < p ≤ .05); primary arms must include both OFF/candidate orders.
- Protected-guard failure = separate STOP (BLOCKED_PROTECTED_GUARD), not a capability claim.

## Available held-out inventory (panel-building basis)
`bench/bbeh23.json` (instances `-0`) and `bench/bbeh23b.json` (instances `-1`) each hold 23 cases, one per family => 46 held-out cases across 23 families: boardgame_qa, boolean_expressions, buggy_tables, causal_understanding, disambiguation_qa, dyck_languages, geometric_shapes, hyperbaton, linguini, movie_recommendation, multistep_arithmetic, nycc, object_counting, object_properties, sarc_triples, shuffled_objects, spatial_reasoning, sportqa, temporal_sequence, time_arithmetic, web_of_lies, word_sorting, zebra_puzzles. The >=6-primary panel across >=2 families is drawable from determinable families; prefer families NOT among bbeh-hard's 7 editor-seen cases for freshness. Each included case needs verified determinability (oracle) before inclusion — complex enumeration delegated to consensus/Astras.

Candidate status (offline check): `bbeh23b/word_sorting-1` determinable in principle (20 words, unique alphabetical sort exists); first-mistake verification (oracle=2, Thought 2) needs full thought-sim -> consensus; family seen in bbeh-hard => fallback not primary. `bbeh23b/object_counting-1` = subset-sum (musical instruments + fruits, oracle=1535) needing categorization of ~100 items -> consensus.

## Status
Spec prepared offline. Actual run requires owner GPU grant / live BW1 native receipts (a1_l23_check validates native receipts via behavior_receipt_gate). This panel is the ready target for the A1 comparison once direction/alpha exist.