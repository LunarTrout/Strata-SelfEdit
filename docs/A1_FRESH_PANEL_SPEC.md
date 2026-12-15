# A1 fresh-panel specification (held-out acceptance prep)

Purpose: A1 acceptance = independent improvement on FRESH held-out tasks at equal actual budget, no degradation. Source must be known public benchmark cases the editor has not seen (AGENTS.md: no synthetic). Editor saw only bbeh-hard's 7 cases; `bench/bbeh23.json` (instances `-0`) and `bench/bbeh23b.json` (instances `-1`) are held-out.

## Proposed panel (dev screening first, then blind)
- Primary family 1 (hypothesis target, multi-hop propagation): `bbeh23b/web_of_lies-1` (fresh instance of the wol task). Identified: target `no,no,yes` for Delfina/Conception/Willian. Partial trace: Willian↔¬Jim↔¬Jaymie↔¬Conception (asked triple interlinked); full determinability needs robust enumeration of ~70 statements → delegated to consensus/Astras (complex code).
- Primary family 2 (breadth, logical/determinable): `bbeh23/dyck_languages-0` — VERIFIED determinable by stack simulation: target=11 (Thought 11 drops a `[`; correct stack `[ < [ ({` vs shown `[ < ( {`).
- Guard (protected regression, separate STOP): `bbeh23/word_sorting-0`.
- Budget: equal actual Max — configured_total=40000, effective_reason=30000, answer_reserve=10000; immutable official grader; `fresh_replay=true` (no baseline cache).

## Decision rule (matches `Strata-L23-A1-offline-evaluation/a1_l23_check.py`)
- dev phase: screening only (`max_two_sided_p=None`); positive = guards_ok AND net_wins ≥ min_net_wins AND losses ≤ max_losses AND gain_families ≥ min_gain_families.
- blind phase: needs ≥2 gaining families + frozen significance threshold (0 < p ≤ .05); primary arms must include both OFF/candidate orders.
- Protected-guard failure = separate STOP (BLOCKED_PROTECTED_GUARD), not a capability claim.

## Status
Spec prepared offline. Actual run requires owner GPU grant / live BW1 native receipts (a1_l23_check validates native receipts via behavior_receipt_gate). This panel is the ready target for the A1 comparison once direction/alpha exist.