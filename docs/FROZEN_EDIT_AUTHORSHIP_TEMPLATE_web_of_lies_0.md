# Frozen weight-space edit — authorship template (web_of_lies-0 DEV smoke)

Authorial prep for the consensus step "after honest OFF → one frozen weight-space edit". Structure + method are
fixed here; **numbers are explicitly TBD pending the real V100 OFF capture** — nothing is invented before the
OFF result exists. Qwen authors hypothesis + numbers; Astras write/verify code.

## Hypothesis (statement-level, site not yet attributed)

The web_of_lies-0 answer triple is decoded after a `reasoning=max` block; a possible decode failure would show as
a wrong triple at the answer-bearing emitted ordinals. The edit targets the resident editable layer **L23**
(`engine_layer=23`, width 2048, live_rank 4) at the captured answer-bearing row, steering the decode toward the
oracle-consistent triple **without** touching prefill or the ordinary spec.

## Inputs required from the honest OFF run (TBD — do not fabricate)

- actual emitted token/ordinal/prefix/row at the answer-bearing positions (native run records these);
- whether the first reachable emitted ordinal is answer-bearing (noted separately per owner);
- the OFF baseline triple + per-token decode behaviour (PASS/FAIL by semantic oracle match `no, no, no`).

## Edit construction method (fixed; numbers pending)

1. Donor direction `u` from the L23 capture contrast (OFF vs a comparable reference), normalized; sign-per-task
   removed (u↔−u invariant). Source: ≥2 preselected DISTINCT natural PASS/FAIL pairs under same budget+grader
   (donor-only priority). **TBD: requires valid donor factors — current `b7e73f6e`/`c0cff4dd`/`adb7d837` are
   negative controls, `60a3f417` INVALID_SITE_PROVENANCE; no valid factor yet.**
2. Site: physical L23 attn_output row at the answer-bearing ordinal (predictor row ≠ emitted token; not
   conflated). **TBD: committed row proof comes from the native run, not old E163 raw x/y.**
3. Dose α via `relative_alpha(u, y, d)` selected on a train split, not the test case. **TBD: pending capture.**
4. Mechanism: factored (not sparse projector); one frozen edit, one hypothesis.

## Guard + comparison

- Protected regression guard cases must not degrade at equal budget (separate STOP if they fail).
- Comparison: OFF baseline vs edited triple on the same web_of_lies-0 request, equal budget (`max_tokens=500`,
  `reasoning_effort=max`, same renderer SHA). Edit improves iff FAIL→PASS on this case **and** no guard regression.
- No format/service mining; grading is semantic oracle match. cap=500 truncation → INFRA, not logical FAIL.

## Status

Template only — offline/read-only. No GPU, no EXE, no Goal/server/keys touched. The frozen edit is authored **only
after** the honest OFF returns real capture data; until then all numeric fields remain TBD by design. Astras own
the capture-enabled cb484 image + linked EXE + scoped owner admission; `a9de2997` disabled build is not run.

Implementability confirmed: the method maps onto existing repo tooling — `tools/derive_donor_u.py`
(SHA `AACD4964BB571714…`), `tools/select_relative_alpha.py` (`F5A052BAEC95ABEE…`),
`tools/assemble_factored_intent.py` (`82225B02004DF66A…`). No new tool is required to author the edit once the
OFF capture supplies the donor contrast.