# EXPERIMENT — cognitive improvement loop (working plan)

Status: **live**. Baseline measurement `bbeh23` (23 BBEH tasks, longest-input case each,
8192-token budget, max thinking) is filling `bench/cache/` via `tools/base_measure.py`
(detached, log `trials/harness/base23.log`).

## 1. Failure map (the input to everything)

For every case in `bench/bbeh23.json` the cached parent trace is compared with `target`.
Classify each failure:

| class | signature | example seen |
|---|---|---|
| `commit` | trace states the right conclusion in words, final letter contradicts it | disambiguation_qa-0: says "genuinely ambiguous", answers (E), target (F) |
| `resolve` | model over-resolves an ambiguity instead of reporting it | (same case, deeper cause) |
| `multi` | emits several options where exactly one is expected | hyperbaton-0: "BD" vs "D" |
| `compute` | arithmetic/logic slip in a multi-step derivation | boolean_expressions-0: (B) vs (A) |
| `table` | computes on the presented data without applying the stated defect/correction | buggy_tables-0: 17.74 vs 14.87 |
| `parse` | mis-reads the given structure (coordinates, ordering constraints) | geometric_shapes-0: (H) vs (E) |

Only `commit`/`resolve`/`multi` classes are addressable by an output-projection edit without
touching reasoning; `compute`/`table`/`parse` are capability limits and are recorded as such,
not faked.

## 2. Hypothesis → adapter

`fit_projection_adapter(pairs, protected, input_format, ridge, protection, rank)` fits a
rank-r correction to an output projection (`qsa_output` / `ssm_output`) at one layer, from
`(failing state, correct state)` snapshot pairs captured at the **answer-commitment
position**. Measured, not asserted: every candidate is first screened with a single-token
logprob probe (`tools/letter_probe.py`, engine `:8082`), then by paired `quick_eval`.

Rules:
- fit on a subset, **test on held-out cases** (same task's second-longest case and other tasks) —
  transfer is the claim, memorisation is not.
- a candidate that only fixes the cases it was fitted on is rejected, not promoted.
- promotion requires a paired win with a real `verdict` (not `unknown`) and no regression on
  the cases the parent already solved.

## 3. Order of operations

1. `bbeh23` base cache completes → full failure map, classified.
2. Build contrast pairs from `commit`-class failures (same trace, corrected commitment).
3. Fit rank-1..4 adapters at 2–3 candidate layers; screen by logprob margin on held-out
   prefixes (seconds per candidate).
4. Paired `quick_eval` (base cached ⇒ only candidate leg is paid) on `bbeh23`.
5. Repeat with the second-longest case per task (`bbeh23b`) as a clean held-out suite.
6. Promote the confirmed leader: `submit_trial` → lease endpoint `:8083` → wire into the
   running Strata (`Run-Strata-Leader-Adapter.bat`) → drive the end-to-end scenario with
   `pi` (agent MCP `strata-selfedit`, model `qwen4-35b-a3b-q4km` on `:8080`).

## 4. Instruments

- `tools/base_measure.py` — resumable parent-cache filler.
- `tools/detach.py` — detached launcher (long jobs must not die with the shell).
- `tools/letter_probe.py` — single-token answer-commitment probe over cached traces.
- `tools/caa_eval.py` — paired base-vs-candidate runner.
- `tools/mk_suite_bbeh.py` — suite builder from upstream BBEH task files.
