# RSI task tree + critical path (offline decomposition)

Goal: confirmed recursive self-improvement A0→A1→A2 via weight-space edits on V100, no training.
Author of hypotheses/numbers = Qwen; Astras write+independently verify code.

## Node decomposition (status)
- N0 offline donor tooling — DONE: `tools/derive_donor_u.py` (u=normalize(mean(y_PASS−y_FAIL)), matching criterion, relative α), synthetic CPU OK.
- N1 single PASS−FAIL contract — DONE: `docs/A1_TRACE_ONLY_OFF_READINESS.md` (no sign-per-task, threshold before controls, OFF row = engineering check).
- N2 research basis — DONE: CAA/PAS/RepEng (mean-difference direction, relative dose, train/test split).
- N3 L23 author intent draft — DONE: `docs/L23_AUTHOR_INTENT_DRAFT.md` (`421f1aa`/`cf533d4`): case_sha256 target wol1=`76ef35e7…`, guard wol0=`83e7a6de…`; dev tokens no=[2083], yes=[9405].
- N4 WOL-1 first-answer derivation — DONE: `docs/L23_WOL1_DERIVATION.md` (`dc1f5f1`): Sherrie=no verifiable chain; genuine-unknown contrast structural.
- N5 L23 edit factors — BLOCKED: mechanism is the FACTORED compiler (`l23_compile.py`, needs explicit lefts 2048 / rights 4096, rank≤4, unconditional `blk.23.attn_output.weight`; sparse projector incompatible). Valid factors must come from an admitted point OFF-capture. b7e73f6e/c0cff4dd/adb7d837 = NEGATIVE CONTROLS (rejected), not sources.
- N6 admitted native prefix IDs — BLOCKED: capture card prepared for trace 2d90f4c7 pre-Sherrie-error (`docs/WOL_CAPTURE_CARD.md`); native-provenance prefix tokenization missing from trace artifacts (t-wol1.tokens candidate provenance-unconfirmed).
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
No existing VERIFIED positive capability result to recurse from: P1 trial bdb6f639 = both_failed x2, control adapter "no justified effect (falsified for capability)"; earlier "+0.5..1.3 positive" in QWEN-LESSONS was a sarc-decode token artifact, not real gain. => RSI must start with a NEW verified edit. b7e73f6e/c0cff4dd/adb7d837 are NEGATIVE CONTROLS (rejected 0W/2L per QWEN-LESSONS + Astra README), not candidates.

## Alternative direction sources checked
trials/projection layer_contrasts (ex1/ex5/ex6) are at layers 3/7/11/19 — NOT L23; donor_* files non-L23. => no valid offline L23 factor source; b7e73f6e rejected (negative control). Factors must come from an admitted point OFF-capture (needs native-provenance prefix + owner approval).

## Current state (consolidated)
- Hypothesis localized: cardinality-propagation failure. Trace1 2d90f4c7 first error at Sherrie step (Vina not added, count 2→1); trace2 5cd02fc7 first error at Kandi step (Orin=Melinda equality). One reproducible causal contrast: Kandi/Raymond step (docs/WOL_CAUSAL_CONTRAST.md). Numbers authored by Qwen.
- Mechanism verified CPU: factored compiler 9 tests OK; QSA OFF-capture 33 checks OK; Native smoke decoder 3 tests OK. Sparse-projector format incompatible with compiler.
- Pipeline ready: capture card (59a0269) → point OFF-capture → factors → `assemble_factored_intent.py` (513b687) → `l23_compile.py` → smoke confirmation → matched A/B on fresh panel → recurse.
- Sole external node: native-provenance prefix artifact + owner-approved GPU capture. No live BW1/Max proof. GPU/server/weights/holdout/registration/Goal untouched.
- Scientific state (wol1): oracle unique (no,yes,no); reliability over 12 runs = 25% correct, heterogeneous failures; failure-mode = unreliable multi-hop propagation (run-dependent), NOT a deterministic equality-collapse bug; least reliable asked value = Leda (7/12) -> edit target = Leda chain (Jerry->Rashida/Sanket/Olympia). Statement-level; no L23 attribution without token IDs; no dose/held-out authoring.