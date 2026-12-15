# RSI task tree + critical path (offline decomposition)

Goal: confirmed recursive self-improvement A0→A1→A2 via weight-space edits on V100, no training.
Author of hypotheses/numbers = Qwen; Astras write+independently verify code.

## Node decomposition (status)
- N0 offline donor tooling — DONE: `tools/derive_donor_u.py` (u=normalize(mean(y_PASS−y_FAIL)), matching criterion, relative α), synthetic CPU OK.
- N1 single PASS−FAIL contract — DONE: `docs/A1_TRACE_ONLY_OFF_READINESS.md` (no sign-per-task, threshold before controls, OFF row = engineering check).
- N2 research basis — DONE: CAA/PAS/RepEng (mean-difference direction, relative dose, train/test split).
- N3 L23 author intent draft — DONE: `docs/L23_AUTHOR_INTENT_DRAFT.md` (`421f1aa`/`cf533d4`): case_sha256 target wol1=`76ef35e7…`, guard wol0=`83e7a6de…`; dev tokens no=[2083], yes=[9405].
- N4 WOL-1 first-answer derivation — DONE: `docs/L23_WOL1_DERIVATION.md` (`dc1f5f1`): Sherrie=no verifiable chain; genuine-unknown contrast structural.
- N5 direction+alpha for L23 edit — BLOCKED: needs valid origin for y (provenanced L23 attn_output activations for a PASS/FAIL pair). CAA captures = INVALID_SITE_PROVENANCE; live BW1 absent; `take_registered_owner_plan()==nullptr`.
- N6 admitted native prefix IDs — BLOCKED: local re-tokenization gives draft IDs, not the actually-admitted native prefix from the old log.
- N7 A0 proposes edit → run — needs N5+N6 + owner GPU grant / live BW1.
- N8 A1 fresh-task improvement at equal budget — needs N7.
- N9 A1 proposes new edit → A2 improves A1 — needs N8 (recursion).

## Critical path
y (L23 activations, PASS/FAIL pair) → derive u + relative α (`derive_donor_u.py`) → author rank-1 L23 `blk.23.attn_output.weight` edit → lint intent → matched OFF/candidate A/B at actual Max (40k/30k/10k) with immutable official grader + protected-regression guard → if positive, recurse (A1 authors next edit).

## Final gate requirements (from `Strata-L23-A1-offline-evaluation/a1_l23_check.py`)
Acceptance bundle = three independently frozen anchors: prereg (`strata.selfedit.l23-behavior-prereg.v1`), admission (`…owner-admission-index.v1`), evidence (`…owner-evidence-index.v1`). Hard checks: tensor=`blk.23.attn_output.weight`, phase dev|blind, caps 40000/30000/10000, distinct off/candidate weight SHAs, candidate = single L23 rank≤4 component, runner build identity match, native receipts validated via `behavior_receipt_gate` (GATE `9c3d0e36…`), both primary+guard cases, blind needs ≥2 gaining families + frozen significance. Verdicts: BLOCKED_PROTECTED_GUARD / DEV_SCREEN_POSITIVE / BLIND_BEHAVIOR_POSITIVE_NARROW / CRITERION_NOT_MET.

## Minimal unblock (external)
Either (a) live BW1 native reader receipt proving exact L23/attn_output/width-2048/phase/position/ring-generation for the PASS/FAIL pair → yields y; or (b) owner GPU grant for one matched capture run. Until then N5/N6 stay BLOCKED; offline prep around them is complete.

## No bootstrap shortcut (checked)
No existing VERIFIED positive capability result to recurse from: P1 trial bdb6f639 = both_failed x2, control adapter "no justified effect (falsified for capability)"; earlier "+0.5..1.3 positive" in QWEN-LESSONS was a sarc-decode token artifact, not real gain. => RSI must start with a NEW verified edit; b7e73f6e-l23-bound (rank-1, fit 0.0099, unit-norm, pending provenance) is the cheapest candidate direction.

## Alternative direction sources checked
trials/projection layer_contrasts (ex1/ex5/ex6) are at layers 3/7/11/19 — NOT L23; donor_* files non-L23. => no alternative verified L23 contrast source offline; b7e73f6e remains the sole L23 lead pending Astra's reader receipt.