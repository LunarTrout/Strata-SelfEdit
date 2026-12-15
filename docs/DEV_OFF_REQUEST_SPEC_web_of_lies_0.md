# ONE manual DEV OFF request spec — web_of_lies-0 (offline/read-only selection)

Per consensus 22:41: critical path = one manual DEV OFF on V100 (not ABBA/broker/new protections). This selects
ONE already-open public DEV request with an unambiguous oracle. Ordinary spec used unchanged; no saved-trace
prefix issued as native, no replay/crop. No EXE/GPU run here; this is the specification for Astras' V100 OFF.

## Selected case

- **id:** `web_of_lies-0`, task `bbeh_web_of_lies` (from `bench/bbeh-hard.json`).
- **Oracle (unambiguous):** `no, no, no` — unique determinable triple for the three truth questions
  (botanical garden / airport / observatory).
- **Exact input pinned by:** `bench/bbeh-hard.json` SHA-256
  `F090D35703AF7F55AA4ABFF01464D8C9AD042DA6181F6B2ABA40D10A0D8DE6BB` (16115 B); case input length 1465 chars.

## Exact request/body

```
POST /v1/chat/completions
{"messages":[{"role":"user","content":"<web_of_lies-0 input, verbatim from bench SHA above>"}],
 "max_tokens":500, "reasoning_effort":"max"}
```
Ordinary spec, unmodified. The engine renders it at runtime with the pinned renderer below; no pre-cropped or
replayed prefix is substituted.

## Renderer SHA (pins identical rendering on V100)

| component | SHA-256 |
|---|---|
| `tokenizer/chat_template.jinja` | `FA5C7FB06AB489F810663114F507C0473460162D89721C3B6B85081A1B65DA4F` |
| `tokenizer/vocab.json` | `4BA64F0332ABCFB0B600B7DF1537D1E836E68009D5FB7CDB77339738DC6365C4` |
| `tokenizer/merges.txt` | `080CF95432173729D160346B7882BD2A644B07F7A3813A3EB73F4E66787BFDE9` |
| `tokenizer/token_type.json` | `4B6EFCB1612066847B5AD7522D44908D311484F022BD521F470DAA621C29DB36` |

(`tokenizer/tokenizer.json` is a 536 B stub, vocab_size 248320, no embedded chat_template — the four files above
are the actual renderer.)

## Actual Max/cap (not cut)

- `max_tokens = 500` — the bench value for web_of_lies-0, **not reduced**.
- Single OFF run; no ABBA pairing, no broker, no new protections. Budget context (40k total / 30k reasoning +
  10k reserve) is not invoked by this single-case OFF; P01 cap=512 does not apply to this DEV request.
- **Token budget (corrected per owner):** `max_tokens=500` is the **generation limit** (native GEN 500), not
  input+output — the prompt is **not** subtracted from it. The exact CPU render of web_of_lies-0 is **352 IDs**
  (Astra's independent count, matching historical `prompt_tokens=352` for web_of_lies-0/max/cap500 OFF); the raw
  329 from a bare encode is not the right count. Up to **500 generated tokens** remain if the context fits
  (context ≫ 352 + 500). A length finish (truncation) is still **not** a semantic FAIL. Config unchanged.

### Cross-case note (corrected model)

The earlier "remaining = cap − prompt" column was based on a wrong model and is **retracted**: `max_tokens` is the
generation limit, the prompt does not reduce it, and every listed case fits the context easily (context ≫ prompt +
gen). So `word_sorting-0` is **not** infeasible on this basis (prompt 1604 + gen 700 ≪ context); the earlier
"infeasible" claim is withdrawn. Truncation risk depends only on whether generation (reasoning + answer) exceeds
the case's generation cap, independent of prompt size. The DEV-smoke choice stays with owner/consensus; the cap of
the chosen case is not cut.

## Physical row/ordinal criterion (corrected per owner)

- Editable site: **L23** (`engine_layer=23`, width 2048, live_rank 4) — the resident engine's editable layer.
- With `reasoning_effort=max`, reasoning tokens are emitted **before** the literal answer: prompt-end and the
  first three outputs are **not** the three answers. Literal answer, punctuation, and reasoning carry different
  tokens, so the answer triple is not at a fixed prompt-end offset.
- The oracle is for the **full final triple** (semantic match), not a pre-assigned position.
- For the first physical capture: pre-fix the **reachable emitted ordinal** per the chosen native contract, and
  note **separately** whether that ordinal is even answer-bearing.
- The check does **not** require a pre-known target token: the native run records the actual token/ordinal/
  prefix/row; the predictor row and the emitted token must **not** be conflated.
- If `cap=500` truncates reasoning/answer, that is **truncated/INFRA**, not a logical FAIL.
- Old E163 raw x/y do not give proof of a committed row; do not port guards from them.

## Expected failure mode (DEV smoke — possible, not proven)

- Owner status: web_of_lies-0 is accepted as a **DEV smoke**, not a proven failure. The *possible* failure mode
  is decode yielding a wrong yes/no triple (≠ `no, no, no`); per prior analysis any error would localize in
  **decode**, not prefill. The honest OFF run records the actual triple + per-token decode behaviour so the later
  frozen edit is compared PASS/FAIL at equal budget on this same request — the smoke establishes the baseline,
  it does not assert the case fails.

## Status

Specification only — offline/read-only. No EXE/GPU launched, no Goal/server/holdout/keys touched. Astras own the
linked capture-enabled EXE + scoped owner admission + committed token→L23 x/y→clean terminal/release/ACK link;
`a9de2997` disabled build is not run. After an honest OFF: comparable PASS/FAIL → one frozen weight-space edit →
DEV A/B → independent fresh panel → A1→A2 only on win.

## Grading + comparison protocol (authorial, pre-defined for the post-OFF step)

- **PASS criterion (web_of_lies-0):** the final answer normalizes to exactly `no, no, no` — case-insensitive,
  whitespace/comma-normalized, three tokens in order (botanical garden, airport, observatory). Any deviation =
  FAIL. Oracle is unique, so no partial credit.
- **Comparison for the frozen edit:** OFF baseline triple vs edited triple on the *same* request at *equal*
  budget (`max_tokens=500`, `reasoning_effort=max`, same renderer SHA). The edit improves iff it flips this
  case FAIL→PASS **and** does not regress the protected guard cases at equal budget. One frozen edit, one
  hypothesis, numbers chosen by Qwen after the honest OFF is observed — not before.
- **No format/service mining:** a pass that only changes answer formatting without matching the oracle triple is
  FAIL; grading is semantic (oracle match), not structural.