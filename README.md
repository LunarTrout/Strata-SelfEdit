# SelfEdit MCP

Local stdio MCP that measures internal activations and builds reversible projection overlays for
the resident Strata/Qwen 4 engine. Registered globally as `strata-selfedit`, so the
tools work from any working directory; the server is `server.py` and speaks hand-rolled JSON-RPC.

## Which interpreter

The `config.yaml` entry runs `Strata/runtime/bin/python/python.exe`. That is the only interpreter
with the engine's own modules (`strata_tokenizer`, `gguf_reader`, `psutil`); a tool that imports them
under another Python fails with `ModuleNotFoundError`, which used to kill the stdio server mid-call.
Tool errors are now contained: the request loop survives any exception.

## Where the engine is

`server.py` resolves the server once at import: `STRATA_TRIAL_SERVER` / `STRATA_SELFEDIT_SERVER`
first, otherwise the first of `127.0.0.1:8083`, `127.0.0.1:8082` that answers `/health`. Diagnostics
(`capture_decode`, `answer_margin`, `route_select`, `apply_factored_live`) post to
`/v1/selfedit/diagnostic` on that same instance.

The legacy directional adapter uses one configured QSA layer. The multilayer 512K profile
can bind composed factors on every QSA and GDN output projection. Use `diagnostic_points` to
query tensor shapes and the slots actually reported by the resident engine. See
[projection diagnostics](docs/PROJECTION_DIAGNOSTICS.md) for the controls and measurements.

## Tool map

| tool | what it does | cost |
|---|---|---|
| `capture_decode` | dump QSA input/output at a generated position (`.input.f32` / `.before.f32`) | one decode |
| `answer_margin` | next-token logits for answer letters after a prefix, no generation | one prefill |
| `route_select` | score a prompt against library entries by causal cosine at their (layer, offset) | N decodes |
| `fit_projection_adapter` | fit rank-r direction from measured snapshots + protected rows | CPU |
| `contrast_proposal`, `mean_contrast` | hand causal contrasts, no least squares | CPU |
| `apply_factored_live`, `apply_factored_multi` | hot-apply a proposal to the resident engine | instant |
| `probe_activations` | mean pre-edit activation per prompt, at the engine's layer | one prefill each |
| `make_direction` | CAA direction from those means, written as a rank-one adapter | CPU |
| `quick_eval` | screening on a hard-bench subset — **background job** | 2 generations per case |
| `prefix_test` | same-prefix causal roll — **background job** | one generation |
| `submit_trial`, `baseline_trial`, `trial_result` | paired evaluation runner | minutes |
| `projection_diagnostic`, `circuit_diagnostic` | launch `probe-paired.py`; read it with `run_status` | subprocess |
| `job_status`, `run_status`, `read_artifact` | collect results without a filesystem | instant |
| `engine_info` | model, max context, captured layer, width, editable layers, factored slots | instant |
| `prepare_engine` | write a lease-server config + launcher for **any** editable layer (and factored slots) | instant |

`quick_eval` and `prefix_test` return `{job_id, status: running}` unless the work finishes inside
`wait_seconds`; poll `job_status`. The MCP client abandons a call after about a minute, while one
max-effort roll takes minutes — that mismatch was the "timeout after 60000 ms" failure.

The lease is exclusive: a concurrent request gets `409 lease_conflict`, so `_bench_chat` backs off
and retries. Two legs that used to collide (and one that silently ran with another run's adapter)
now serialise instead.

## Artifacts

- `adapters/` — content-addressed rank-one JSON, not a LoRA GGUF. Coefficients describe
  `y' = y - alpha u (u^T y)` at the named output; `u` is normalized, the dimension comes from the
  real Q4_K_M header, and no weights are written. `alpha < 0` amplifies the direction, `alpha > 0`
  removes it.
- `activations/` — activation means (`*.mean.f32` plus a JSON record per id).
- `trials/projection/` — capture jobs, proposals and diagnostic runs.
- `trials/jobs/` — background job records read by `job_status`.
- `bench/` — suites and the per-case parent cache (`cache/effort-<effort>/*.json`). Cache keys hash
  the case text **and** the model name, so `reference_align` also indexes traces by case id; a model
  rename no longer orphans them.
- `logs/` — runtime logs; `logs/build/` — compiler output from `build-*.bat`.
- `docs/` — runbook, evidence, diagnostics contract, directory note.
- `archive/` — superseded leaders and one-off probes.

## Layer rule — any adapter is allowed

A process captures **one** layer, but nothing limits which one:

- `capture_decode` and every fitting path (`fit_projection_adapter`, `contrast_proposal`, `mean_contrast`,
  `route_select`) run on **any** editable layer of the live engine — verified on 15 and 39 against a
  layer-23 server.
- `write_adapter` / `make_direction` refuse a mismatched `blk.N.*` **by default** (a silent mismatch costs a
  trial leg) and accept it with `allow_any_layer: true`, returning a `warnings` entry that the adapter is
  offline until an engine runs on that layer.
- `prepare_engine(layer=N, port=…)` writes the whole start set for layer N: `lease-server/b/startup-lN.cfg`,
  an optional `factored-l*.cfg`, the derived engine config and a `start-lease-server-lN-p*.ps1` launcher.
  It starts nothing — one model fits the GPU, so stop the resident server first.
- `engine_info` reports what is live right now: `engine_layer`, `engine_width`, `max_context`, and every
  editable layer, so a mismatch is visible before a single token is generated.

For CAA specifically, activation means come from the engine's own probe, so `probe_activations` follows the
captured layer; to collect at another layer, start an engine on it (`prepare_engine`) and rerun.

Factored edits need slots declared at startup: `prepare_engine(layer=N, factored_layers=[...])` writes
`STRATA_FACTORED_ADAPTER_FILE` (up to 8 layers) and drops `--prompt-cache`, which both factored edits and the
projection diagnostics refuse.

## Launchers

Two self-edit launchers sit in the StrataPortable root and both use port 8083 (one GPU, one engine):

| file | config | context |
|---|---|---|
| `Run-Strata-Qwen-SelfEdit-262K.bat` | `lease-server/config-b-8083-fast-262k-kv.json` | 262 144, native RoPE |
| `Run-Strata-Qwen-SelfEdit-500K.bat` | `lease-server/config-b-8083-fast-500k-kv.json` | 500 000, `--rope-scaling yarn --rope-scale 1.91` |

The 500 K config is the 262 K one plus the two rope flags the engine itself asks for above the trained
context (`262144 × 1.91 ≈ 500 000`); without them positions past 262 144 rotate by angles the model never
saw. Each launcher keeps its own log under `logs/selfedit/lease-fast-*/`, tails it when the port is already
taken, and prints which engine occupies it.

## Lease protocol

`GET /v1/adapter-leases/capabilities` advertises `strata.output-projection.lease.v1` and
`expire_resets_state=true` once the hook is wired. `POST /v1/adapter-leases` acquires a 10 s lease,
`POST /v1/adapter-leases/renew` extends it every 3 s, `DELETE /v1/adapter-leases` releases it;
renew and release require the token. Abrupt console closes rely on server-side expiry. Before
admitting new inference the server must check expiry and invalidate KV/GDN across adapter epochs; a
failed reset must refuse further inference.

## Leader launcher

`Run-Strata-Leader-Adapter.bat` lives in the StrataPortable root. The holder checks 127.0.0.1:8080
for an expiry-safe hook before loading an adapter; `leader.json` here holds the validated
`adapter_id` and `trial_id`. The trial record must be content-addressed, passed, and match the
candidate and its parent — the holder reads it once at startup and sends the full hashed lineage.

## Build

`build-hot-selfedit.bat` (SM60 / q4_lite) and `build-projection-diagnostic.bat` build the
experimental checkout in `strata-test-src` into `strata-test-build`; logs land in `logs/build/`.
`probe-offline.py` runs baseline / alpha-zero / nonzero cases on an idle GPU with fresh state per
case and records first native logits, elapsed time and minimum free RAM; see `trials/smoke-*/result.json`.

## Evidence so far

On the V100, Nsight captured one 95-row prefill projection and four decode graph executions of
`apply_rank_one` (`trials/smoke-a24fde54972b42de920dfa17b72e4d74/selfedit-trace.nsys-rep`). The
baseline and alpha-zero first logits differed by up to 0.6884, so zero-strength parity was **not**
established; the first generated token and the eight-token continuation matched across the three
cases. Analytical displacement is not a behaviour score — use `quick_eval` or `submit_trial`.
