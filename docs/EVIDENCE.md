# Evidence log — generation-level causal checks

Each record is a *paired* run on the same prompt, same engine, same max-thinking
budget: base (arm off) → armed (one library entry applied) → restore (arm off
again). Temperature 0. A record is only valid if `restore` reproduces `base`
exactly in behaviour (token count is the fingerprint); otherwise KV/arm state
leaked and the number is worthless.

Grader: suite grader (`server._norm_answer` vs case target), suite `bbeh-hard-mt`
(Qwen4-35B-A3B Q4_K_M, SelfEdit hot server on :8083).

## 2026-12 — entry `boolean-0`, case `boolean_expressions-0`

Entry: layer 3, rank-1 factored direction, position 1295, target letter `E`,
proposal `trials/projection/dbc3f152ce6b47398dcd353ebb01c87c.proposal.json`
(fit from a failing trace vs a donor trace of the same case).

| run | arm | ok | answer | completion tokens | elapsed |
|-----|-----|----|--------|-------------------|---------|
| base (cached baseline `bbeh-hard-mt`) | off | **False** | `(D)` | 6785 | 180.8 s |
| armed (`apply_factored_live` enable) | on  | **True**  | `E`   | 5112 | 132.0 s |
| restore (`apply_factored_live` disable) | off | **False** | `(D)` | 6785 | 181.3 s |

Restore reproduces base **exactly** (6785 tokens, same wrong letter), so the flip
is caused by the arm and not by sampling drift, prompt cache or engine state.

Artifacts: `trials/harness/pair-boolean-0-boolean_expressions-0.json`,
`trials/projection/8ee5d3bfdf654b0fb83530e067cacb6c/output/factored.cfg` (armed
descriptor), `trials/projection/e2b87bd8acf54af78ade1d38bc7e0ec8/output/factored.cfg`
(disable descriptor).

Caveat: single case, single entry. Generalisation is a separate question — the
specificity control (`boolean-0` applied to `word_sorting-1`, a case it was not
fitted on) is recorded below as it completes.
