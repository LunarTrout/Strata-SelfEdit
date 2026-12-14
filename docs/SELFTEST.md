# SelfEdit: paired run in one process (item 1)

## What was built

The prototype used to bake the strength into captured CUDA graphs and refuse `--serve`.
A running engine could not be switched, and `probe-offline.py` compared three cold
processes, so engine-to-engine variation was indistinguishable from the edit effect.

The engine now keeps the edit behind a **device descriptor**:

- `engine/src/kernels/cuda/selfedit.cu`: `apply_rank_one` reads `edit_on`, `alpha` and the
  probe flag from device memory at every execution. The captured graph holds only the
  stable pointers, so one graph runs base, α=0 and α≠0 without re-capture.
- The same kernel owns a probe ring: per execution it records `alpha`, `rows`, `enabled`
  and `uᵀy` of row 0 **before and after** the edit; `probe_begin`/`probe_end` reset and
  read the ring between requests (`.ring.json`, `.row0.before.f32`, `.row0.after.f32`).
- `generate.cpp`: `STRATA_SELFEDIT_ALLOW_SERVE=1` opens `--serve` for the probe only (no
  lease, no capability published). Serve request keys:
  - `selfedit=off|<alpha>` — device state before the request's first launch;
  - `proj_dump=<prefix>` — arm the projection probe for this request;
  - `dump_first_logits=<path>` — this request's first-window logits, written exactly there.
- `STRATA_STATE_HASH=1` now also works when the probe is armed, so a request can print a
  full session fingerprint (GDN recurrence, PLE history, QSA K/V and indexer, MTP).

`probe-paired.py` runs the whole series in **one process**: `--serve --prompt-cache 0`
makes `resume == 0` and `session_zero()` zero the residual, GDN, QSA K/V + indexer and the
PLE history before every request; the script sends the same prompt with `selfedit=` and
compares the dumps. Weights and the CUDA context are loaded once.

## Result matrix

Same prompt (`engine-hook/probe-prompt.tokens`, 95 tokens), max-new 8, greedy, spec 6,
expert cache 128 + profile, one process, six requests per run.

| Run | Suffix draft | CPU share | base→base | α=0 vs base | α≠0 vs base | return to base | trials/ |
|---|---|---|---|---|---|---|---|
| deterministic control | 0 | off | **bitwise 0.0** | **bitwise 0.0** | max\|Δ\| 0.9296, 248 320 changed | **bitwise 0.0** | `paired-0d9b451b…` |
| share only | 0 | adaptive | 1.0071 / 1.1083 | 1.4686 | 1.0550 | 0.9555 | `paired-7585fa79…` |
| suffix only | 3 | off | **bitwise 0.0** | **bitwise 0.0** | 0.9296 | **bitwise 0.0** | `paired-b9791f64…` |
| working profile | 3 | fixed 0.65 | **bitwise 0.0** | **bitwise 0.0** | 1.0833 | **bitwise 0.0** | `paired-7e9c22ad…` |
| working profile + state hash | 3 | fixed 0.65 | **bitwise 0.0** | **bitwise 0.0** | 1.0833 | **bitwise 0.0** | `paired-ef59ca6f…` |
| shuffled control | 0 | off | edit/base/zero ×2: repeats identical in logits **and full state hash** | | | | `paired-67e7a1f2…` |

The 8-token continuation `62 17 15 15 15 15 15 53349` is the same in every case: this
diagnostic edit does not move the argmax here, it changes the distribution.

## Causal effect at the projection output

Layer 3 (`blk.3.attn_output.weight`), probe ring of one request:

- base (`enabled=0`): no dots recorded; the node runs and does nothing.
- α=0 (`enabled=1`): `dot_before == dot_after` bit for bit — prefills −0.534094, windows
  0.098292 / −0.071205; the call itself changes nothing.
- α=1: the same `dot_before` values, `dot_after == 0.0` — the rank-one step removes the
  component along `u` exactly (row 0; 9 executions = 1 prefill chunk of 95 rows + 8
  decode windows).
- return to base: `enabled=0` again, logits bitwise equal to the first base.

## Where the old 0.6884 came from

The adaptive prompt CPU share splits the streamed experts between the CPU pool and the GPU
by measured timing, so two cold processes (and two requests in one process) can compute
different experts on different engines and round differently. With the share fixed
(`STRATA_PREFILL_CPU_SHARE=0.65`) or off, the engine is bit-identical request to request.
The suffix drafter is deterministic once its policy has seen a request: its first request
of the process accepts a different draft pattern (`5/5` then `5/6`), which changes the
internal decode K/V but not the first-window logits; the working profile is still bitwise
equal on the compared logits.

Shuffled order (`edit, base, zero, edit, base, zero`) with the fixed share: repeated cases
match in logits **and** in the full state hash (`gdn`, `ple`, `tail`, `pooled`, `kv`), so no
KV/GDN state leaks between requests and the result does not depend on the order of cases.

## Cross-process confirmation

`probe-offline.py` (three cold processes) with `STRATA_PREFILL_CPU_SHARE=0`:
`zero_matches_baseline: true`, base and α=0 share the same logits SHA-256
(`22db12f3…`), α=1 differs by 0.9295647740364075 and has the same SHA-256 as the
in-process edit case (`194456154f…`). So once the prompt CPU share is pinned the first
logits are identical across processes *and* across the offline/serve prompt paths; the old
0.6884 base-vs-zero gap was the adaptive share, not the edit code.

## Reproduction

```
python probe-paired.py 1eea8278390cc28ac51103b9 engine-hook/probe-prompt.tokens \
    --suffix-draft 3 --cpu-share 0.65 --state-hash
```

## Rank-r factored adapter and MCP tools (2026-12-10)

- Engine: the factored operator is now rank-r, `y += sum_r a_r (b_r^T x)`. Descriptor:
  `layer [rank] left right`; buffers are rank-major (`rank*2048` left, `rank*4096` right).
  Startup configures a maximum rank (currently 4, zero factors); hot reloads may use any
  rank 1..4 through `active_rank`.
- Hot apply verified on the resident engine without a restart: rank-2 proposal, layer 3 ->
  `max|dlogit| = 5.112`, all 248320 logits changed; rollback bit-exact `0.0`.
- Python/MCP: `fit_rank_r` and `fit_projection_adapter(..., rank)` write
  `rank_r_cpu_proposal` (`lefts`/`rights`); `apply_factored_live(proposal, layer, enable)`
  applies/removes the factor on the running server and persists for following chat requests;
  snapshots accept `input_format="f32"`. MCP schemas expose `rank`, `apply_factored_live`
  and the f32 format; the MCP process needs one restart to load them.
- Fit quality on three boolean success/failure pairs: rank 1/2/3 train error 0.97-0.99,
  held-out > 1.0. The prompt-level low-rank map does not transfer across questions, so the
  rank-r path is an engine capability, not yet a cognitive win.
- Decode-time capture is implemented: the verify window runs inside a CUDA graph, so the
  QSA input/output at a generated position are recorded by a device kernel into a stable
  8-slot ring (`capture_kernel` in `projection_diagnostic.cu`), and the host reads the ring
  after the window (`capture_read`). Request keys: `decode_layer`, `decode_position`,
  `decode_prefix`; MCP tool `capture_decode(adapter_id, tokens, layer, position, max_new)`.
  Verified: layer 3, position 1202 of an 8-token generation wrote `decode.input.f32`
  (4096 floats) and `decode.before.f32` (2048 floats). The ring is allocated at engine
  start, before the window warm-up captures the graphs.
- The boolean-0 question is a genuine max-thinking failure: both the plain and the
  "verify every step" prompts answer D (the latter runs into the 5000-token cap), so there
  is no same-question success donor from the base; a correct authored trace is the next
  donor candidate for a decode-time fit.
- Hot factored persistence bug fixed: with `STRATA_FACTORED_ADAPTER_FILE` set, the engine
  used to call `set_rank_one(req_factored == "on")` on every request, so a chat request
  without `factored=on` silently disabled the factor set by `apply_factored_live`. The flag
  now changes only when the request names it; `factored=off` still disables explicitly.
- Decode-time fit test: the authored correct trace for boolean-0 was captured at its last
  token (position 1295), and the failing generation at 1295 (max_new 96) and at 4360
  (max_new 3163). Rank-1 fit error 0.31 (matched 1295) / 0.24 (4360). With the x10 edit the
  chat completion changed from 4364 to 3774 tokens but the answer stayed D. A capture
  position must be a token that is processed, not the last emitted token: with max_new N
  the QSA of position prompt+N-1 never runs.
- Causal win on BBEH boolean-0 in Max Thinking: the rank-2 x5 decode-time factor
  (`e208920c332b4a27932d322040708102` scaled x5, layer 3) changes the output from D (base,
  4364 tokens) to E (correct, 4239 tokens). Off -> D, on -> E, both repeated; the base and
  edited tails differ in the E evaluation. The factor does not transfer to boolean-5: with
  it on the model answers C (target D), so this is a targeted fix, not a general capability.
  The fit used the correct authored trace at position 1295 and the failing states at
  1295/4360.
- Held-out test of the family factor: rank-2 fit on boolean-0 and boolean-1 (their failing
  states at position 1295 and their authored correct traces), protected by the boolean-2
  success trace. On boolean-5 (base A, target D) the factor answers C at x1 and A at x5 —
  no fix. The single-question win does not generalize to another question of the same
  family; the direction is question-specific.
- Hand causal contrast (no training): `contrast_proposal(source, donor, input_format,
  magnitude)` takes `left = normalize(y_correct - y_failing)` and
  `right = normalize(x_correct - x_failing)`; the magnitude is the only free knob. On
  boolean-0, source 65930d (failing, position 1295) -> donor c6a197 (correct trace, same
  position), magnitude 5 gives E (4304 tokens); the base is D. This is a measured causal
  difference, not a least-squares fit.
- The local Qwen4 editor, asked to propose the first edit, returned the pair with source
  and donor swapped (source = correct trace, donor = failing state) and magnitude 5. Applied
  as proposed, it derailed the reasoning: 5000 tokens, no final answer. The corrected
  direction (failing -> correct) is the one that produces E.
- boolean-5 with its own hand contrast (matched position 1226) at magnitude 5 derailed
  (5000 tokens, no answer); the mismatched pair gave C. The magnitude must be chosen per
  question by a dose-response, and the direction must be validated (source is the failing
  state) before a full run.
- Accumulation attempt (rank-4 hand stack of the ex0/ex1/ex5/ex6 contrasts, target_shift
  1.5): boolean-0 stays E, but boolean-1 changes from A to E (target C) — the ex0 row's
  small gain at the ex1 state is enough to flip it. The gains matrix `right_i . x_state`
  is diagonal-dominant (1.55/1.88/2.09/2.52 on the own state), so routing by the max gain
  is feasible for covered questions; held-out boolean-7 selects the boolean-6 row (+1.04)
  because it has no row of its own.
- The ex1 own contrast does not fix the question: source at 1295 (donor final 1305, a
  10-token mismatch) gives E; the matched 1305 source gives a gain of only 0.316 against
  the donor-source input difference, and at target_shift 1.5 the answer stays A. The ex1
  failure resists the single layer-3 edit; the next causal step is a layer sweep
  (7/11/19) for that state pair.
- Layer sweep for boolean-1 paid off: the contrast gains at layers 3/7/11/19 are
  0.32/1.45/1.85/2.64. The L3 and L7 contrasts at target_shift 1.5 leave the answer A, but
  the **L19** contrast turns it to C (correct, 3772 tokens). The layer with the largest gain
  was the causally loaded one, and the cheap gain matrix (no generation) predicted it.
  boolean-0 is fixed at L3; the per-question library is now a (layer, contrast) pair.
- Fast measurement: `answer_margin(tokens, letters)` runs one prefill of a reasoning prefix
  up to "Answer:" and returns the next-token logits for the answer letters from
  `dump_first_logits` (mode `logits` in `selfedit_hot`). 3.7 s for a 1294-token prefix versus
  ~130 s for a full 4000-token generation. First reading on the authored boolean-0 trace
  prefix: A 9.35, C 8.98, B 8.77, E 8.71, D 7.52 — the generic authored trace does not make
  E the model's own next token, so the donor trace's reasoning quality matters. This is the
  screening metric for edits before full runs.
- Research notes (methods worth adopting): CAA averages the last-token contrast over many
  pairs (a statistic, not training) and steers all tokens after the prompt at a mid layer;
  function vectors (Google) add the last-token vector at early-middle layers; activation
  patching measures the causal effect as a logit-difference change; the logit lens decodes
  intermediate layers through the final head. CAA reports the steering effect transfers
  across layers.
- The margin does not predict the regenerated outcome: the base's own boolean-0 reasoning
  prefix (5569 tokens) gives D 27.11 vs E 15.12 — D on top by 11.8, matching the wrong
  answer. The layer-3 target_shift 1.5 edit, which flips the full chat to E, moves this
  margin by only ~0.1 (D 26.04, E 14.12). The margin reads the local next-token distribution
  on the fixed prefix; the full run regenerates the reasoning under the edit and diverges.
  Screening must therefore use a short generation (first tens of tokens) or the full run;
  the margin stays useful for state-level and donor-quality checks.
- The CAA-style mean contrast (`mean_contrast` over the boolean-0/1/5/6 pairs at layer 3,
  target_shift 0.5, gain 0.837) does not generalize: on held-out boolean-7 it answers C
  instead of the target D (base E). A single averaged direction across different questions
  changes the answer but does not produce the correct one. The working pattern remains the
  per-question (layer, contrast) pair — boolean-0 at L3, boolean-1 at L19 — so the library
  plus routing is the next construction, not a single mean vector.
- Multi-slot factored engine (the library): the startup descriptor holds up to 8 layer slots
  (3/7/11/19 configured with zero rank-1 factors), the graph captures a kernel at each, and
  a hot reload selects the slot by the descriptor layer. `factored=on` is exclusive — the
  selected slot on, all others off; `factored=off` clears all. Verified with no restart:
  boolean-1 at L19 -> C, then hot switch to L3 -> boolean-0 -> E. This makes the
  per-question (layer, contrast) library usable on one resident engine.
- Held-out boolean-7 is now fixed by the same causal method: the layer sweep gives gains
  1.48/2.68/3.69/3.16 at layers 3/7/11/19 (output differences 2.89/3.31/2.88/2.29); the L11
  contrast at target_shift 1.5 turns the base E into D (correct, 3772 tokens). The library
  now has three entries — boolean-0 L3 -> E, boolean-1 L19 -> C, boolean-7 L11 -> D — all
  hot-switchable on the multi-slot engine.
- Automatic routing: the library entries carry a relative offset (boolean-0 L3 o94,
  boolean-1 L19 o74, boolean-7 L11 o69); a test prompt is scored by the cosine between its
  state at (entry.layer, test_len + entry.offset) and the entry's input direction. Raw
  cosine routes 2/3 — boolean-1 (0.567) loses to boolean-7 (0.638). Per-entry calibration
  with the leave-one-out mean/std of the cosines (a statistic, not training) gives z-scores
  and routes 3/3: boolean-0 z=4.3, boolean-1 z=17.3, boolean-7 z=1.7. The calibration makes
  the layer-scale difference between entries harmless.
- boolean-5 resists the layer sweep: gains 2.09/2.53/3.39/3.74 and output differences
  3.38/3.42/2.90/2.27 at layers 3/7/11/19. L19 (highest gain) leaves the answer A, L7 gives
  B, L11 gives C — all wrong (target D); the earlier L3 x5 run derailed. The highest gain is
  necessary but not sufficient: boolean-5 needs a different donor trace, a later position,
  or a different mechanism. The library stays at three verified entries.
- boolean-6 also resists the generic-trace sweep: gains 2.52/2.41/3.25/3.56 and output
  differences 3.14/3.30/2.90/2.42 at layers 3/7/11/19; the base D became B (L19), A (L7),
  A (L11) — none is the target C. Together with boolean-5 this points to the donor trace
  quality: the verified entries (0/1/7) used the same generic assertions but happened to
  work; the hard pair needs a real step-by-step evaluation. The next tool is a boolean
  expression evaluator that produces the true option values and a trace with actual
  subexpression steps.
- The boolean evaluator `bench/bbeh_bool.py` is built and verified: it rewrites the options
  (not/and/or, comparisons, max/min, capital facts) and is **10/10** on examples 0-9
  (0 E, 1 C, 2 E, 3 D, 4 C, 5 D, 6 C, 7 D, 8 A, 9 A). Real step-by-step donor traces are
  now generated instead of generic assertions.
- boolean-5 with the real trace (3808 tokens; the failing source captured at the trace's
  final position, 2662 generated tokens) still resists the conclusion-point edit: L3 -> B,
  L19 -> C, L11 -> A, all wrong (target D). The failure is reasoning-level: a single-layer
  edit at the conclusion state does not repair the arithmetic path. The next mechanism must
  act at several positions/layers or on the reasoning tokens, not only at the end.
- Multi-position mean for boolean-5: the real-trace donor and the failing source captured at
  positions 1500/2200/2900/3800 at L19 (output differences 5.02-5.44, input differences
  11.6-13.6). The mean input direction aligns weakly with the individual sources (gain
  0.113), forcing alpha 21.3 at target_shift 1.5; applied, the generation derailed (5000
  tokens, repeated phrases, no answer). Averaging the per-position differences cancels the
  direction — per-position or multi-layer edits are the next candidates, not a mean over
  positions.
- Per-position contrasts for boolean-5 at L19: gains 0.252/0.439/0.101/0.284 at positions
  1500/2200/2900/3800, versus 3.447 at the conclusion position 3807. The best intermediate
  position (2200, alpha 5.06) turned the base A into E with a compressed 1901-token
  generation ending "all five: A, B, C, D, E" — still wrong. The correct-trace input
  difference is nearly orthogonal to the failing state at intermediate positions, so one
  linear direction cannot bridge them; only the conclusion position has a usable gain, and
  there the edit yields C. The ex5/ex6 pair is at the ceiling of the single-direction
  conclusion edit.
- Multi-layer factored mode is built: the engine now parses an N-line descriptor
  (`reload_factored_multi`), `factored=multi` enables every loaded slot (`set_multi`), the
  hot server validates `factored_multi.cfg`, and `apply_factored_multi` / the MCP tool stage
  2-8 proposals at once. Boolean-5 with the L3+L11+L19 real-trace contrasts applied together
  still gives C (target D); the individual layers gave B, A, C. The sum does not create the
  missing step — the three directions are alternative wrongs, not parts of one correction.
- Speed on the resident engine (8192, qwen4-35b-a3b-q4km, parallel 1, gpu 0; medians of
  three runs after one warm-up): base vs factored L19 rank-1. Short prompt (29 tokens):
  TTFT 0.387 -> 0.391 s, decode 41.0 -> 41.9 tok/s. Long prompt (1147 tokens): TTFT
  1.457 -> 1.354 s, decode 40.1 -> 39.6 tok/s. The edit's overhead is within run noise;
  switching on/off takes 0.2-0.3 s at the request boundary; VRAM 3.8 GiB. The previous
  build (`strata-cdlogits7.exe`) refuses the trunk40 pack ("expert geometry is not whole
  blocks"), so its side of the comparison stays at the recorded profile.
- Lease double-holder: with holder A active, a second acquire returns 409 lease_conflict
  ("An adapter is already leased."); A's renew returns 200; after A's release the slot is
  free and B acquires it (200 active). The lease's exclusive-holder semantics hold, so the
  last unverified part of item 2 is closed.
- The CAA leader was revoked after a Max Thinking regression: BBEH boolean-2 is solved by
  the bare model only in Max Thinking (E, 3778 tokens) and the adapter answered A at the
  same budget.

Engine: `strata-test-build/strata.exe`, SHA-256 recorded in every `result.json`; artifacts
(logits, ring JSON, row dumps, engine log, stdout log) live in `trials/paired-*/`.
