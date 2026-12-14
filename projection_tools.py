"""MCP tools for opt-in direct projection experiments and CPU proposals."""
import json
import hashlib
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

from projection_analysis import analyze_weight_transfer, decode_q4_k, fit_rank_one, fit_rank_r, load_projection

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "trials" / "projection"
# Names are the contract; the numbers are the engine's. Keep this table next to the kernel comment.
GATE_MODE_CODE = {"always": 0, "relu_cos": 1, "step": 2}
LOGS = ROOT.parent / "logs/selfedit/probe"
ENGINE = ROOT / "strata-test-build/diagnostics/strata.exe"


def _live_server(candidates):
    """Pick the first engine that answers /health, so tools follow the live instance."""
    for url in candidates:
        try:
            with urllib.request.urlopen(url.rstrip("/") + "/health", timeout=0.4) as response:
                response.read(1)
            return url
        except Exception:
            continue
    return candidates[0]


# Any resident engine can serve the diagnostic surface; point this at the instance
# under test so experiments are never pinned to a server another run is using.
HOT_SERVER = (os.environ.get("STRATA_SELFEDIT_SERVER") or os.environ.get("STRATA_TRIAL_SERVER")
              or _live_server(["http://127.0.0.1:8083", "http://127.0.0.1:8082"]))

# The weights the OFFLINE tools read must be the resident model's, not always the first one ever unpacked here:
# Swift ships a different trunk (same tensor names and shapes, different quantization), so reading Qwen4-35B-A3B-
# trunk40.gguf while the engine holds Swift would report another model's numbers as this model's.  Set
# STRATA_SELFEDIT_NATIVE to the trunk the engine loaded; the default stays the Qwen4 file.
def native_model():
    """Resolve the resident trunk at call time instead of freezing it at import.

    Order: STRATA_SELFEDIT_NATIVE, then leader.json's trunk (the published model), then the Qwen4 default.
    A stale import-time constant silently reports another model's weights as this model's.
    """
    env = os.environ.get("STRATA_SELFEDIT_NATIVE")
    if env:
        return Path(env)
    try:
        leader = json.loads((ROOT / "leader.json").read_text(encoding="utf-8-sig"))
        trunk = (leader or {}).get("trunk")
        if trunk:
            candidate = ROOT.parent / "models/qwen4" / trunk
            if candidate.exists():
                return candidate
    except Exception:
        pass
    return ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"


NATIVE = native_model()
PLE = ROOT.parent / "models/qwen4/Qwen4-35B-A3B-ple.gguf"


def available_snapshots(limit=6):
    """Newest captured snapshots, used to explain a bad artifact reference."""
    found = [path for path in WORK.rglob("*.before.f32") if path.is_file()]
    found.sort(key=lambda path: path.stat().st_mtime)
    return [path.relative_to(ROOT).as_posix() for path in found[-limit:]]


def workspace_file(reference):
    path = Path(reference)
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError("Artifact must be inside SelfEditMCP.")
    if not path.exists():
        hint = ROOT / "trials" / "projection" / Path(str(reference).replace("\\", "/").rstrip("/")).name
        if hint.is_dir():
            found = sorted(hint.rglob("*.before.f32"), key=lambda item: item.stat().st_mtime)
            if found:
                return workspace_file(found[-1])
        raise ValueError("No such artifact: %s. Newest captured snapshots: %s"
                         % (reference, ", ".join(available_snapshots()) or "none yet"))
    if path.is_dir():
        found = sorted(path.rglob("*.before.f32"), key=lambda item: item.stat().st_mtime)
        if found:
            return workspace_file(found[-1])
        raise ValueError("Directory holds no .before.f32 snapshot: %s" % reference)
    file = path.resolve()
    if not file.is_relative_to(ROOT.resolve()) or not file.is_file():
        raise ValueError("Artifact must be a file in SelfEditMCP.")
    return file


def launch_projection_run(adapter_id, tokens, options, margin_tokens, plan=None, max_new=1):
    if not isinstance(adapter_id, str) or not re.fullmatch(r"[a-f0-9]{24}", adapter_id):
        raise ValueError("Expected a SelfEdit setup adapter ID.")
    if not isinstance(tokens, list) or not 2 <= len(tokens) <= 8192 or any(
        type(value) is not int or value < 0 for value in tokens
    ):
        raise ValueError("Pass 2вЂ“8192 nonnegative token IDs, including the final input token.")
    if type(max_new) is not int or not 1 <= max_new <= 8192:
        raise ValueError("max_new must be in [1, 8192].")
    if margin_tokens is not None:
        if not isinstance(margin_tokens, list) or len(margin_tokens) != 2 or any(
            type(token) is not int or token < 0 for token in margin_tokens
        ):
            raise ValueError("Provide two token IDs for the preferred and alternative actions.")
        options.extend(["--margin-tokens", *map(str, margin_tokens)])
    run = uuid.uuid4().hex
    directory = WORK / run
    directory.mkdir(parents=True)
    request = directory / "prompt.tokens"
    request.write_text(",".join(map(str, tokens)), encoding="ascii")
    output = directory / "output"
    if plan is not None:
        plan_file = directory / "plan.json"
        plan_file.write_text(json.dumps(plan, allow_nan=False), encoding="utf-8")
        options.extend(["--circuit-plan", str(plan_file)])
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / (run + ".log")
    command = [sys.executable, str(ROOT / "probe-paired.py"), adapter_id, str(request),
               "--hot-server", HOT_SERVER, "--out", str(output), "--max-new", str(max_new), *options]
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join(["C:/Windows/System32", "C:/Windows", env.get("PATH", "")])
    env["PYTHONUNBUFFERED"] = "1"
    with log.open("wb") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, creationflags=flags,
                                   cwd=str(ROOT), env=env)
    return {"run_id": run, "pid": process.pid, "result_path": str(output / "result.json"), "log_path": str(log),
            "note": "Uses the already loaded experimental Strata. Check the log or result path for its outcome."}


def start_projection_diagnostic(adapter_id, tokens, layer, position, operation="qsa_output", donor=None,
                                margin_tokens=None):
    if type(layer) is not int or layer < 0 or type(position) is not int or position < 0:
        raise ValueError("Choose a nonnegative layer and prefill position.")
    if operation not in {"qsa_output", "ssm_output"}:
        raise ValueError("Unknown projection operation.")
    options = ["--projection-layer", str(layer), "--projection-position", str(position),
               "--projection-operation", operation]
    if donor:
        path = workspace_file(donor)
        if path.stat().st_size > 65536 * 4:
            raise ValueError("Projection donor is too large.")
        options.extend(["--projection-donor", str(path)])
    return launch_projection_run(adapter_id, tokens, options, margin_tokens)


def start_circuit_diagnostic(adapter_id, tokens, plan, margin_tokens=None, prefill_chunk=1024, max_new=1):
    if type(prefill_chunk) is not int or prefill_chunk <= 0:
        raise ValueError("Use a positive prefill chunk size.")
    return launch_projection_run(adapter_id, tokens, ["--prefill-chunk", str(prefill_chunk)], margin_tokens, plan, max_new)

def start_factored_trial(adapter_id, tokens, proposal, layer, margin_tokens=None):
    if type(layer) is not int or layer < 0:
        raise ValueError("Choose a nonnegative QSA layer.")
    factor_file = workspace_file(proposal)
    if factor_file.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("The factored proposal exceeds the size limit.")
    options = ["--factored-proposal", str(factor_file), "--factored-layer", str(layer)]
    return launch_projection_run(adapter_id, tokens, options, margin_tokens)

def snapshot(reference, input_format):
    file = workspace_file(reference)
    suffix = ".before.f32"
    if not file.name.endswith(suffix):
        raise ValueError("Snapshot references must end in .before.f32.")
    prefix = str(file)[:-len(suffix)]
    workspace_file(prefix + (".input.f32" if input_format == "f32" else ".input.u16"))
    return load_projection(prefix, input_format)


def analyze_projection_weights(tensor, snapshots, input_format):
    if not isinstance(snapshots, list) or not 1 <= len(snapshots) <= 64:
        raise ValueError("Pass 1вЂ“64 projection snapshots.")
    if not re.fullmatch(r"blk\.\d+\.(attn_output|ssm_out)\.weight", tensor):
        raise ValueError("Select an attention or GDN output projection.")
    import numpy as np
    from gguf_reader import GGUFFile
    # The shared ggml decoder, not a hand-rolled Q4_K one: Swift keeps these projections as Q5_K and Q6_K, so the
    # analyzer must take whatever block quant the resident file uses (measure_weight_slice already decodes them).
    from strata_quants import BLOCK, dequantize

    file = GGUFFile(NATIVE)
    weight = next((item for item in file.tensors if item.name == tensor), None)
    if weight is None or len(weight.shape) != 2:
        raise ValueError(f"{tensor} is absent from {file.path.name}, or is not a two-dimensional matrix.")
    quant = weight.type_name
    if quant not in BLOCK:
        raise ValueError(f"{file.path.name} holds this one as {quant}, which no block decoder covers here.")
    width, rows = weight.shape
    if width * rows > 16_777_216:
        raise ValueError("Matrix exceeds the CPU analysis size limit.")
    block, stride = BLOCK[quant]
    if width % block:
        raise ValueError(f"{quant} rows are not aligned to {block}-element blocks.")
    with file.path.open("rb") as stream:
        stream.seek(file.data_start + weight.offset)
        raw = stream.read(rows * (width // block) * stride)
    decoded = dequantize(np.frombuffer(raw, dtype=np.uint8).reshape(rows, (width // block) * stride), quant)
    matrix = np.asarray(decoded, dtype=np.float32).reshape(rows, width)
    inputs, outputs = zip(*(snapshot(ref, input_format) for ref in snapshots))
    return {"tensor": tensor, "model": file.path.name, "quantization": quant,
            **analyze_weight_transfer(matrix, inputs, outputs)}


def measure_weight_slice(tensor, row_start, row_count, column_start, column_count, expert=None, source="trunk"):
    """Measure a rectangular weight region without loading its full GGUF tensor."""
    import numpy as np
    from gguf_reader import GGUFFile
    from strata_quants import BLOCK, dequantize
    model_files = {"trunk": NATIVE, "ple": PLE}
    if source not in model_files:
        raise ValueError("source must be trunk or ple")
    file = GGUFFile(model_files[source])
    target = next((item for item in file.tensors if item.name == tensor), None)
    if target is None or len(target.shape) not in (2, 3):
        raise ValueError("Choose a two-dimensional GGUF tensor or a three-dimensional expert tensor.")
    width, rows = target.shape[:2]
    if len(target.shape) == 3:
        if type(expert) is not int or not 0 <= expert < target.shape[2]:
            raise ValueError("Choose a valid expert index for the tensor.")
    elif expert is not None:
        raise ValueError("The chosen tensor has no expert axis.")
    values = (row_start, row_count, column_start, column_count)
    if (any(type(value) is not int for value in values) or row_start < 0 or column_start < 0 or
            not 1 <= row_count <= 4096 or column_count < 1 or row_start + row_count > rows or
            column_start + column_count > width or row_count * column_count > 262144):
        raise ValueError("Slice is outside the tensor or above the 262144-value limit.")
    quant = target.type_name
    if quant not in BLOCK:
        raise ValueError(f"Weight slicing does not yet decode {quant}.")
    block, stride = BLOCK[quant]
    if width % block:
        raise ValueError("Tensor rows are not aligned to the quantization blocks.")
    first = column_start // block
    blocks = (column_start + column_count + block - 1) // block - first
    left = column_start - first * block
    pieces = []
    with file.path.open("rb") as stream:
        for index in range(row_start, row_start + row_count):
            stream.seek(file.data_start + target.offset + (((expert or 0) * rows + index) * (width // block)
                                                            + first) * stride)
            data = stream.read(blocks * stride)
            if len(data) != blocks * stride:
                raise ValueError("Unexpected end of GGUF tensor.")
            pieces.append(data)
    raw = b"".join(pieces)
    decoded = dequantize(np.frombuffer(raw, dtype=np.uint8).reshape(row_count, blocks * stride), quant)
    selected = np.asarray(decoded, dtype=np.float32).reshape(row_count, blocks * block)[:, left:left + column_count]
    if not np.isfinite(selected).all():
        raise ValueError("Slice contains non-finite weights.")
    blob = selected.astype("<f4").tobytes()
    digest = hashlib.sha256(blob).hexdigest()
    WORK.mkdir(parents=True, exist_ok=True)
    artifact = WORK / (digest + ".weights.f32")
    if not artifact.is_file():
        temp = artifact.with_suffix("." + uuid.uuid4().hex + ".tmp")
        temp.write_bytes(blob)
        temp.replace(artifact)
    return {"tensor": tensor, "source": source, "model": file.path.name, "expert": expert, "quantization": quant,
            "shape": [row_count, column_count], "row_start": row_start, "column_start": column_start,
            "min": float(selected.min()), "max": float(selected.max()),
            "rms": float(np.linalg.norm(selected.astype(np.float64)) / math.sqrt(selected.size)),
            "sha256": digest, "artifact": artifact.relative_to(ROOT).as_posix()}

def _factored_error(detail, prefix="Live factored apply failed: "):
    """Turn the engine's factored refusals into the exact deployment change they require."""
    text = prefix + detail
    if "not configured at server startup" in detail:
        text += ("\nThe lease server needs STRATA_FACTORED_ADAPTER_FILE (rows: layer rank left right) and must run "
                 "without --prompt-cache; a ready config is lease-server/config-b-8084-factored.json.")
    elif "No factored adapter is configured" in detail:
        text += ("\nThe descriptor never reached the engine: it reads <STRATA_SELFEDIT_ROOT>/trials/projection/"
                 "<job_id>/output/factored.cfg, and that layer must be one of the startup slots.")
    return text


def apply_factored_live(proposal, layer, enable=True, server=HOT_SERVER):
    """Apply a fitted rank-r proposal to the already resident engine without a restart.

    The engine reads the descriptor at the request boundary, reloads factors and flips the
    device flag.  The factor persists for subsequent chat requests until applied off."""
    if type(layer) is not int or layer < 0:
        raise ValueError("Choose a nonnegative QSA layer.")
    if type(enable) is not bool:
        raise ValueError("enable must be a boolean.")
    factor_file = workspace_file(proposal)
    if factor_file.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("Factored proposal exceeds the size limit.")
    from circuit_trials import stage_factors

    job = uuid.uuid4().hex
    work = WORK / job / "output"
    work.mkdir(parents=True)
    rank, left, right = stage_factors(factor_file, work, "factored")
    descriptor = work / "factored.cfg"
    descriptor.write_text(f"{layer} {rank} {left} {right}\n", encoding="utf-8")
    body = {"job_id": job, "arm": "factored" if enable else "base",
            "mode": "factored" if enable else "base", "tokens": [1, 1], "max_new": 1}
    request = urllib.request.Request(server + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise ValueError(_factored_error(exc.read().decode("utf-8", "replace"))) from exc
    return {"job_id": job, "rank": rank, "enabled": enable, "engine_pid": result.get("engine_pid"),
            "descriptor": str(descriptor),
            "note": "The factor persists for subsequent chat requests until applied off."}


def apply_factored_multi(entries, enable=True, server=HOT_SERVER):
    """Apply several per-layer factors at once (one descriptor line per layer)."""
    if not isinstance(entries, list) or not 2 <= len(entries) <= 8:
        raise ValueError("Pass 2вЂ“8 {layer, proposal} entries.")
    if type(enable) is not bool:
        raise ValueError("enable must be a boolean.")
    from circuit_trials import stage_factors

    job = uuid.uuid4().hex
    work = WORK / job / "output"
    work.mkdir(parents=True)
    rows, ranks = [], []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Each entry needs layer and proposal.")
        layer = entry.get("layer")
        if type(layer) is not int or layer < 0:
            raise ValueError("Choose a nonnegative QSA layer.")
        factor_file = workspace_file(entry.get("proposal"))
        if factor_file.stat().st_size > 4 * 1024 * 1024:
            raise ValueError("Factored proposal exceeds the size limit.")
        rank, left, right = stage_factors(factor_file, work, f"m{layer}")
        rows.append(f"{layer} {rank} {left} {right}")
        ranks.append(rank)
    descriptor = work / "factored_multi.cfg"
    descriptor.write_text("\n".join(rows) + "\n", encoding="utf-8")
    body = {"job_id": job, "arm": "factored" if enable else "base",
            "mode": "factored_multi" if enable else "base", "tokens": [1, 1], "max_new": 1}
    request = urllib.request.Request(server + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise ValueError(_factored_error(exc.read().decode("utf-8", "replace"),
                                         "Live factored multi apply failed: ")) from exc
    return {"job_id": job, "ranks": ranks, "enabled": enable, "descriptor": str(descriptor),
            "engine_pid": result.get("engine_pid"),
            "note": "The factors persist for subsequent chat requests until applied off."}


def capture_decode(adapter_id, tokens, layer, position, max_new=8):
    """Capture the QSA input/output at a generated position on the resident engine.

    The verify window is CUDA-graph captured; the engine records the target into stable device
    memory and the host reads it after the window.  Files: `<prefix>.input.f32` / `.before.f32`."""
    if not isinstance(adapter_id, str) or not re.fullmatch(r"[a-f0-9]{24}", adapter_id):
        raise ValueError("Expected a SelfEdit setup adapter ID.")
    if not isinstance(tokens, list) or not 2 <= len(tokens) <= 8192 or any(
            type(value) is not int or value < 0 for value in tokens):
        raise ValueError("Pass 2вЂ“8192 nonnegative prompt token IDs.")
    if type(layer) is not int or layer < 0 or type(position) is not int or position < 0:
        raise ValueError("Choose a nonnegative layer and absolute position.")
    if type(max_new) is not int or not 1 <= max_new <= 8192:
        raise ValueError("max_new must be in [1, 8192].")
    if position < len(tokens) - 1:
        raise ValueError("Decode capture needs a position at or past the prompt (generated tokens).")
    job = uuid.uuid4().hex
    work = WORK / job / "output"
    work.mkdir(parents=True)
    prefix = work / "decode"
    body = {"job_id": job, "arm": "decode", "mode": "decode_capture", "tokens": tokens,
            "max_new": max_new, "layer": layer, "position": position, "prefix": prefix.as_posix()}
    request = urllib.request.Request(HOT_SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise ValueError("Decode capture failed: " + exc.read().decode("utf-8", "replace")) from exc
    return {"job_id": job, "engine_pid": result.get("engine_pid"), "position": position,
            "input": str(prefix) + ".input.f32", "before": str(prefix) + ".before.f32"}


def contrast_proposal(source, donor, input_format, magnitude=1.0, target_shift=None):
    """Build a hand causal contrast between a failing state and a correct one.

    No optimization and no least squares: the output direction is the measured difference
    y_correct - y_failing, the input direction is x_correct - x_failing.  The edit moves the
    failing output by `alpha * gain`; `gain = right . x_failing` is measured from the captured
    source, and if it is negative the input direction is flipped so the edit always moves
    toward the donor.  `target_shift` (a fraction of the source output norm) chooses alpha
    directly; otherwise `magnitude` is used as the raw alpha."""
    x_s, y_s = snapshot(source, input_format)
    x_d, y_d = snapshot(donor, input_format)
    if len(x_s) != len(x_d) or len(y_s) != len(y_d):
        raise ValueError("Source and donor widths differ.")
    dy = [b - a for a, b in zip(y_s, y_d)]
    dx = [b - a for a, b in zip(x_s, x_d)]
    ny = math.sqrt(sum(v * v for v in dy))
    nx = math.sqrt(sum(v * v for v in dx))
    if ny == 0 or nx == 0:
        raise ValueError("The contrast direction is zero.")
    right = [v / nx for v in dx]
    gain = sum(r * x for r, x in zip(right, x_s))
    if abs(gain) < 1e-9:
        raise ValueError("The contrast input direction is orthogonal to the source input.")
    if gain < 0:
        right = [-v for v in right]
        gain = -gain
    base_norm = math.sqrt(sum(v * v for v in y_s))
    if target_shift is not None:
        if type(target_shift) not in (int, float) or not 0 < target_shift <= 4:
            raise ValueError("target_shift must be a positive fraction up to 4.")
        alpha = target_shift * base_norm / gain
    else:
        if type(magnitude) not in (int, float) or not 0 < magnitude <= 1000:
            raise ValueError("magnitude must be a positive number up to 1000.")
        alpha = float(magnitude)
    left = [v / ny * alpha for v in dy]
    applied = alpha * gain / base_norm if base_norm else None
    # lefts/rights are stored alongside left/right so the hand contrast feeds pack_factored_adapter and
    # build_projection_program without a manual rewrite (both expect list-valued rows).
    proposal = {"kind": "hand_contrast", "rank": 1, "left": left, "right": right,
                "lefts": [left], "rights": [right],
                "magnitude": alpha, "target_shift": target_shift, "gain": gain,
                "left_norm": ny, "right_norm": nx, "source_output_norm": base_norm,
                "applied_relative_shift": applied, "source": str(source), "donor": str(donor)}
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (uuid.uuid4().hex + ".proposal.json")
    path.write_text(json.dumps(proposal, allow_nan=False), encoding="utf-8")
    return {"proposal_path": str(path), "rank": 1, "magnitude": alpha,
            "target_shift": target_shift, "gain": gain,
            "left_norm": ny, "right_norm": nx,
            "applied_relative_shift": applied,
            "relative_output_shift": (ny / base_norm if base_norm else None)}


def compile_wsp_adapter(mode="thought_patch", pairs=None, protected=None, tensor="blk.23.attn_output.weight",
                        rank=1, ridge=0.1, protection=10.0, target_shift=0.5, input_format="fp16",
                        router_layers=1, threshold_percentile=99):
    """Closed-form operator assembly (no gradient step) for the three mechanisms the plan names.

    thought_patch: whitened ridge fit of the contrast rows, restricted to the null space of the protected
    principal components, with the output direction projected into the null space of the next layer's MoE
    router weights so the edit does not re-route experts. gated_neuron: a Fisher/LDA detector direction plus
    a p99 threshold, i.e. zero contribution on normal tokens by construction. spherical_columns keeps the
    L2 norm so greedy decoding does not break its stopping. Only modes that the resident kernel can apply
    today (thought_patch, rank) are marked runnable; gate/norm fields are emitted for factored_kernel_v2.
    """
    import numpy as np
    if mode not in {"thought_patch", "gated_neuron", "spherical_columns"}:
        raise ValueError("mode must be thought_patch, gated_neuron or spherical_columns.")
    if not isinstance(pairs, list) or len(pairs) < 1:
        raise ValueError("Pass at least one measured pair.")
    inputs, deltas = [], []
    for pair in pairs:
        x, y = snapshot(pair["source"], input_format)
        _, donor = snapshot(pair["donor"], input_format)
        inputs.append(np.asarray(x, dtype=np.float64))
        deltas.append(np.asarray(donor, dtype=np.float64) - np.asarray(y, dtype=np.float64))
    guards = [np.asarray(snapshot(ref, input_format)[0], dtype=np.float64) for ref in (protected or [])]
    X = np.vstack(inputs)
    D = np.vstack(deltas)
    sigma = np.cov(X.T) + ridge * np.eye(X.shape[1])
    whitened_rows = X @ np.linalg.inv(np.linalg.cholesky(sigma)).T
    guard_rows = np.vstack(guards) if guards else np.empty((0, X.shape[1]))
    # The shared fit_rank_r already handles input/output widths of different sizes; whitening and the
    # protected null space are supplied as extra rows so the same code path produces both factors.
    from projection_analysis import fit_rank_r
    result = fit_rank_r(list(whitened_rows), list(D), list(guard_rows), rank, ridge, protection)
    lefts, rights = result["lefts"], result["rights"]
    left = [value * target_shift for value in lefts[0]]
    right = rights[0]
    notes = []
    if router_layers:
        import sys as _sys
        tools = ROOT.parent / "Strata/runtime/bin/tools"
        if str(tools) not in _sys.path:
            _sys.path.insert(0, str(tools))
        from gguf_reader import GGUFFile
        index = int(tensor.split(".")[1]) + router_layers
        name = f"blk.{index}.ffn_gate_inp.weight"
        import struct as _struct
        reader = GGUFFile(str(native_model()))
        row = next((t for t in reader.tensors if t.name == name), None)
        size = row.expected_bytes() if row is not None else None
        decoded = None
        if size:
            with open(str(native_model()), "rb") as handle:
                handle.seek(row.offset)
                raw = handle.read(size)
            if row.type_name == "F32":
                import struct as _st
                decoded = np.frombuffer(raw, dtype="<f4").astype(np.float64).reshape(row.shape[1], row.shape[0])
            elif row.type_name.endswith("_K"):
                decoded = np.asarray(decode_q4_k(raw, row.shape[1], row.shape[0]), dtype=np.float64)
            else:
                decoded = None
        if decoded is not None and np.all(np.isfinite(decoded)):
            try:
                null = np.eye(decoded.shape[1]) - np.linalg.pinv(decoded) @ decoded
                projected = null @ np.asarray(left)
            except np.linalg.LinAlgError:
                projected = None
            if projected is not None:
                kept = float(np.linalg.norm(projected) / max(float(np.linalg.norm(left)), 1e-9))
                notes.append(f"router null-space kept {kept:.3f} of the shift ({row.type_name})")
                left = projected.tolist()
            else:
                notes.append(f"{name} linear algebra failed; router null-space not applied")
        else:
            notes.append(f"{name} quant {getattr(row, 'type_name', '?')} not decoded; router null-space not applied")
    proposal = {"kind": f"wsp_{mode}", "rank": rank, "tensor": tensor,
                "lefts": [np.asarray(left).tolist()], "rights": [np.asarray(right).tolist()],
                "target_shift": target_shift, "notes": notes}
    if mode == "gated_neuron":
        mean_guard = float(np.linalg.norm(guards[0])) if guards else 1.0
        # The detector must be a unit vector in the input space; without it the gate columns are empty and
        # the packer silently downgrades the component to an unconditional edit.
        import numpy as _np
        gate_vec = _np.asarray(right, dtype=_np.float64)
        gate_norm = float(_np.linalg.norm(gate_vec))
        if gate_norm > 0:
            proposal["gate"] = [(_np.asarray(gate_vec) / gate_norm).tolist()]
        # Engine numbering (projection_diagnostic.cu:434): 0 always, 1 relu_cos max(0, cos-tau), 2 hard step.
        # The spec text lists 1 as step and 2 as relu_cos, so names are resolved here instead of by number.
        proposal.update({"gate_mode": GATE_MODE_CODE["relu_cos"], "preserve_norm": True,
                         "thresholds": [round(float(np.percentile(np.abs(guards), threshold_percentile)) / mean_guard, 4)]
                         if guards else [0.5]})
    if mode == "spherical_columns":
        proposal["preserve_norm"] = True
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (uuid.uuid4().hex + ".proposal.json")
    path.write_text(json.dumps(proposal, allow_nan=False), encoding="utf-8")
    return {"proposal_path": str(path), "rank": rank, "mode": mode, "notes": notes,
            "runnable_today": mode != "gated_neuron"}


def causal_site_scan(tokens, candidates, margin_tokens=None, adapter_id=None, max_new=1):
    """Rank (layer, direction) candidates by measured first-logit change, not by proposal size.

    Each candidate is run through probe-paired on the resident engine; a site only counts when its
    rollback leg reproduces the baseline bitwise, so drift is reported instead of mistaken for an effect.
    The scan is expensive by construction вЂ” keep `candidates` short and tokens modest.
    """
    import subprocess
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Pass at least one candidate with a proposal path and layer.")
    script = ROOT / "probe-paired.py"
    if isinstance(tokens, (str, Path)):
        token_path = Path(tokens)
        token_list = [int(value) for value in token_path.read_text(encoding="utf-8").replace("\n", "")
                      .replace(",", " ").split() if value.strip()]
    else:
        token_list = list(tokens)
        token_path = WORK / uuid.uuid4().hex / "scan.tokens"
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(",".join(map(str, token_list)), encoding="ascii")
    if len(token_list) < 2:
        raise ValueError("Need at least two tokens to compare first logits.")
    rows = []
    for candidate in candidates:
        # probe-paired.py validates the positional adapter as a 24-hex ID from write_adapter;
        # "off"/None is rejected there, so require a real ID and record a refusal instead of passing it.
        adapter_arg = candidate.get("adapter") or adapter_id
        row = {"layer": candidate.get("layer"), "name": candidate.get("name")}
        if not adapter_arg or not re.fullmatch(r"[a-f0-9]{24}", str(adapter_arg)):
            row["error"] = "causal_site_scan needs a real 24-hex adapter ID; 'off' is rejected by probe-paired.py"
            rows.append(row)
            continue
        command = [sys.executable, str(script), str(adapter_arg),
                   str(token_path), "--max-new", str(max_new), "--hot-server", HOT_SERVER]
        if candidate.get("proposal"):
            command += ["--factored-proposal", str(candidate["proposal"]), "--factored-layer", str(candidate["layer"])]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=3600)
        directory = (completed.stdout or "").strip().splitlines()
        # Check exit status and non-empty stdout before touching result.json; never call None.is_file().
        if completed.returncode != 0 or not directory:
            row["error"] = (completed.stderr or completed.stdout)[-400:] or f"exit={completed.returncode}, empty stdout"
            rows.append(row)
            continue
        result_path = Path(directory[-1]) / "result.json"
        if not result_path.is_file():
            row["error"] = (completed.stderr or completed.stdout)[-400:]
            rows.append(row)
            continue
        data = json.loads(result_path.read_text(encoding="utf-8"))
        cases = data.get("cases") or []
        baseline = cases[0].get("logit_margin") if cases else None
        edited = cases[1].get("logit_margin") if len(cases) > 1 else None
        rollback_equal = (data.get("factored") or data.get("circuit") or {}).get("rollback_logits_equal")
        row.update({"baseline_margin": baseline, "edited_margin": edited,
                    "delta": round(edited - baseline, 4) if isinstance(baseline, (int, float)) and
                    isinstance(edited, (int, float)) else None,
                    "controlled": bool(rollback_equal), "result": str(result_path)})
        rows.append(row)
    ranked = sorted((row for row in rows if row.get("delta") is not None), key=lambda row: -abs(row["delta"]))
    return {"candidates": len(candidates), "ranking": ranked, "rows": rows,
            "note": "only controlled rows (bitwise rollback) may be read as an effect"}


def paired_contrast_stats(pairs, input_format="fp16", half=2):
    """Signal quality of contrast rows before any adapter is built from them.

    rho is the mean cosine between the per-pair deltas, kappa = n*rho^2/d predicts whether that many rows
    can carry a direction in d dimensions (small kappa means the fit is a random direction), and the
    split-half cosine checks it is not one outlier pair. This is the cheap gate the doc asks for: refuse
    to build when the signal is below what n rows can support.
    """
    import math as _math
    if not isinstance(pairs, list) or len(pairs) < 2:
        raise ValueError("At least two pairs are needed for a contrast statistic.")
    import numpy as np
    deltas = []
    for pair in pairs:
        _, y = snapshot(pair["source"], input_format)
        _, donor = snapshot(pair["donor"], input_format)
        deltas.append(np.asarray(donor, dtype=np.float64) - np.asarray(y, dtype=np.float64))
    norms = np.linalg.norm(deltas, axis=1)
    if not np.all(norms > 0):
        raise ValueError("A pair has a zero-norm delta; it carries no direction.")
    unit = deltas / norms[:, None]
    gram = unit @ unit.T
    off = (gram.sum() - len(gram)) / (len(gram) * (len(gram) - 1))
    rho = max(off, 0.0)
    d = int(deltas[0].size)
    n = len(deltas)
    left, right = unit[:n // half], unit[n - n // half:]
    split = float(left.mean(axis=0) @ right.mean(axis=0)) if len(left) and len(right) else None
    floor = n * rho ** 2 / d
    return {"pairs": n, "width": d, "rho": round(rho, 4), "kappa": round(floor, 4),
            "split_half_cosine": round(split, 4) if split is not None else None,
            "verdict": "supportable" if floor >= 1.0 else "underpowered"}


def subspace_preflight(pairs, protected, input_format="fp16", components=8, trials=6):
    """Fit inside the protected principal subspace and falsify it against equal-effort nulls.

    kappa = n*rho^2/d says a rank-one fit over d=2048 cannot carry a direction from tens of pairs, so the
    effective dimension must come down: keep the top `components` directions of the protected states, fit
    there, and compare the held-out residual with a random direction and shuffled targets in that same
    subspace. Returns the numbers and a verdict; nothing is written to the engine.
    """
    import numpy as np
    if not isinstance(pairs, list) or len(pairs) < 3:
        raise ValueError("At least three pairs are needed for a subspace leave-one-out.")
    rows = []
    for pair in pairs:
        x, y = snapshot(pair["source"], input_format)
        _, donor = snapshot(pair["donor"], input_format)
        rows.append((np.asarray(x, dtype=np.float64), np.asarray(donor, dtype=np.float64) - np.asarray(y, dtype=np.float64)))
    guards = np.vstack([np.asarray(snapshot(ref, input_format)[0], dtype=np.float64) for ref in protected]) \
        if protected else np.empty((0, rows[0][0].size))
    # The subspace lives in input space, so the right singular vectors are the basis, not the left ones.
    basis = (np.linalg.svd(guards, full_matrices=False)[2][:components].T
             if len(guards) >= components else None)
    if basis is None:
        return {"verdict": "no_subspace", "reason": "protected rows do not span the requested components"}
    # Coordinates in the subspace: each row dotted with the basis directions.
    X = np.vstack([row[0] for row in rows]) @ basis
    D = np.vstack([row[1] for row in rows])
    rng = np.random.default_rng(17)

    def loo(order=None):
        residual, scale = 0.0, 0.0
        for index in range(len(rows)):
            train = [i for i in range(len(rows)) if i != index]
            coefficients = np.linalg.lstsq(X[train], D[train], rcond=None)[0]
            prediction = X[index] @ coefficients
            wanted = order[index] if order is not None else rows[index][1]
            residual += float(np.sum((prediction - wanted) ** 2))
            scale += float(np.sum(wanted ** 2))
        return residual / max(scale, 1e-9)

    base = loo()
    randoms = []
    for _ in range(trials):
        shuffled = [rng.standard_normal(row[1].size) for row in rows]
        randoms.append(loo(shuffled))
    permuted = [rows[(i + 1) % len(rows)][1] for i in range(len(rows))]
    shuffled_null = loo(permuted)
    random_mean = float(np.mean(randoms))
    return {"components": int(basis.shape[1]), "pairs": len(rows), "loo_relative": round(base, 6),
            "random_null_mean": round(random_mean, 6), "shuffled_null": round(shuffled_null, 6),
            "verdict": "useful" if base < min(random_mean, shuffled_null) else "noise"}


def preflight_falsify(pairs, protected, input_format="fp16", ridge=0.1, protection=10.0, rank=1, trials=8):
    """Offline filter before an adapter spends an ABBA trial.

    Fits leave-one-out on the training pairs and compares the held-out residual against two
    equal-effort nulls: a same-norm random direction and shuffled targets. A candidate that does not
    beat both nulls is noise, and paying for a paired run to learn that is the expensive way to fail.
    Splits must be made by source_id upstream; this only measures what is handed to it.
    """
    import random as _random
    from projection_analysis import fit_rank_one
    if not isinstance(pairs, list) or len(pairs) < 2:
        raise ValueError("preflight needs at least two pairs so leave-one-out is defined.")
    rows = []
    for pair in pairs:
        x, y = snapshot(pair["source"], input_format)
        _, donor = snapshot(pair["donor"], input_format)
        rows.append((x, [a - b for a, b in zip(donor, y)]))
    guards = [snapshot(ref, input_format)[0] for ref in protected]

    def loo(target_order=None):
        residuals, scale = [], []
        for index in range(len(rows)):
            train = [rows[j] for j in range(len(rows)) if j != index]
            x_test, delta_test = rows[index]
            fit = fit_rank_one([row[0] for row in train], [row[1] for row in train], guards, ridge, protection)
            # Rank one predicts (x @ right) along left; the held-out residual compares that vector.
            gain = sum(x_test[i] * fit["right"][i] for i in range(len(fit["right"])))
            prediction = [gain * value for value in fit["left"]]
            wanted = target_order[index] if target_order is not None else delta_test
            residuals.append(sum((a - b) ** 2 for a, b in zip(prediction, wanted)))
            scale.append(sum(v * v for v in wanted))
        return sum(residuals) / max(sum(scale), 1e-9)

    base = loo()
    rng = _random.Random(17)
    null_random = []
    for _ in range(trials):
        shuffled_rows = [(row[0], [rng.gauss(0.0, 1.0) for _ in row[1]]) for row in rows]
        saved = rows[:]
        rows[:] = shuffled_rows
        null_random.append(loo())
        rows[:] = saved
    permuted = [rows[(i + 1) % len(rows)][1] for i in range(len(rows))]
    null_shuffle = loo(permuted)
    return {"loo_relative": round(base, 6), "random_null_mean": round(sum(null_random) / len(null_random), 6),
            "shuffled_null": round(null_shuffle, 6), "pairs": len(pairs),
            "verdict": "useful" if base < min(sum(null_random) / len(null_random), null_shuffle) else "noise"}


def score_sequence_logprobs(prefix_tokens, target_tokens, alt_tokens=None, adapter_id=None,
                            letters=None, tokens_file=None):
    """Teacher-forced log-prob of a whole sequence instead of one letter's margin.

    answer_margin scores a single next token after the prefix, which says nothing about multi-token
    answers ("[[0, 1], [1, 0]]", "write_file vs repeat", "</think> vs another loop turn"). This walks the
    prefix plus each candidate step by step and sums log p(step | context) under the deterministic logits
    dump, so a target and an equally long alternative are compared on the same footing. Returns the
    difference; positive means the model prefers `target_tokens` over `alt_tokens`.
    """
    def read(path):
        return [int(value) for value in Path(path).read_text(encoding="utf-8").replace("\n", "")
                .split(",") if value.strip()]

    prefix = read(tokens_file) if tokens_file else list(prefix_tokens or [])
    target = list(target_tokens)
    alt = list(alt_tokens) if alt_tokens else None
    if not 2 <= len(prefix) <= 8192 or any(type(value) is not int or value < 0 for value in prefix):
        raise ValueError("Pass a prefix of 2-8192 nonnegative token IDs.")
    if not target or any(type(value) is not int or value < 0 for value in target):
        raise ValueError("target_tokens must be nonempty nonnegative IDs.")
    if alt is not None and (not alt or any(type(value) is not int or value < 0 for value in alt)):
        raise ValueError("alt_tokens must be nonempty nonnegative IDs.")

    import math as _math
    def sequence_logprob(ids):
        total = 0.0
        context = list(prefix)
        for step in ids:
            values, logits_path = _first_logits(context, adapter_id=adapter_id)
            size = len(values)
            if not 0 <= step < size:
                raise ValueError(f"target token {step} is outside the vocabulary ({size}).")
            top = max(values)
            total += (values[step] - top) - _math.log(sum(_math.exp(v - top) for v in values))
            context.append(step)
        return total

    target_lp = sequence_logprob(target)
    result = {"prefix_tokens": len(prefix), "target_tokens": target, "logprob": round(target_lp, 4),
              "adapter": adapter_id or "off"}
    if alt is not None:
        alt_lp = sequence_logprob(alt)
        result["alt_tokens"] = alt
        result["alt_logprob"] = round(alt_lp, 4)
        result["difference"] = round(target_lp - alt_lp, 4)
    return result


def _first_logits(tokens, adapter_id=None):
    """One deterministic prefill: the dumped first-token logits for this context."""
    import struct as _struct
    job = uuid.uuid4().hex
    work = WORK / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "seq", "mode": "logits", "tokens": list(tokens), "max_new": 1}
    if adapter_id:
        body["adapter"] = adapter_id
    request = urllib.request.Request(HOT_SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            response.read()
    except urllib.error.HTTPError as exc:
        raise ValueError("Logit dump failed: " + exc.read().decode("utf-8", "replace")[:400]) from exc
    path = work / "seq.logits"
    if not path.is_file():
        raise ValueError("the engine did not write seq.logits for this job.")
    return [v for v, in _struct.iter_unpack("<f", path.read_bytes())], str(path)


def answer_margin(tokens=None, letters=("A", "B", "C", "D", "E"), tokens_file=None):
    """Next-token logit margin for answer letters after the supplied prefix (one prefill).

    This is the fast measurement: the engine reads the prefix (a reasoning trace up to
    "Answer:"), and the dumped first logits give P(letter) without generating the answer.
    Tokens may be passed directly or as a comma-separated file path."""
    if tokens_file is not None:
        tokens = [int(value) for value in
                  Path(tokens_file).read_text(encoding="utf-8").replace("\n", "").split(",") if value.strip()]
    if not isinstance(tokens, list) or not 2 <= len(tokens) <= 8192 or any(
            type(value) is not int or value < 0 for value in tokens):
        raise ValueError("Pass 2вЂ“8192 nonnegative token IDs of the reasoning prefix.")
    if not isinstance(letters, (list, tuple)) or not letters or any(
            not isinstance(letter, str) or len(letter) != 1 or letter not in "ABCDEFGH" for letter in letters):
        raise ValueError("letters must be single A-H letters.")
    import struct as _struct
    job = uuid.uuid4().hex
    work = WORK / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "margin", "mode": "logits", "tokens": tokens, "max_new": 1}
    request = urllib.request.Request(HOT_SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise ValueError("Answer margin failed: " + exc.read().decode("utf-8", "replace")) from exc
    path = work / "margin.logits"
    if not path.is_file():
        raise ValueError("the engine did not write margin.logits for this job; the lease binary must "
                         "serve mode='logits' with the dump path it was given")
    values = [v for v, in _struct.iter_unpack("<f", path.read_bytes())]
    tools = ROOT.parent / "Strata/runtime/bin/tools"
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    try:
        from strata_tokenizer import Tokenizer
    except Exception as exc:                      # noqa: BLE001 - interpreter without the runtime deps
        raise ValueError(f"the answer tokenizer is unavailable in this interpreter ({type(exc).__name__}: "
                         f"{exc}); run the server with Strata's bundled python") from exc
    tokenizer = Tokenizer.from_gguf(str(NATIVE))
    scored = {}
    for letter in letters:
        ids = []
        for text in (" " + letter, letter):
            ids.extend(tokenizer.encode(text))
        scored[letter] = max(values[token] for token in ids if 0 <= token < len(values))
    ordered = sorted(scored.items(), key=lambda item: item[1], reverse=True)
    return {"logits_path": str(path), "engine_pid": result.get("engine_pid"),
            "letter_logits": {key: round(value, 4) for key, value in scored.items()},
            "top": ordered[0][0], "margin": round(ordered[0][1] - ordered[1][1], 4),
            "ranking": [item[0] for item in ordered]}


def mean_contrast(pairs, input_format, target_shift=0.5):
    """CAA-style mean hand contrast over several failing->correct pairs (a statistic).

    The output direction is the mean of (y_correct - y_failing), the input direction the mean
    of (x_correct - x_failing), both normalized; no least squares.  The magnitude is the mean
    source output norm times target_shift divided by the measured mean gain."""
    if not isinstance(pairs, list) or not 1 <= len(pairs) <= 64:
        raise ValueError("Pass 1-64 pairs.")
    if type(target_shift) not in (int, float) or not 0 < target_shift <= 4:
        raise ValueError("target_shift must be a positive fraction up to 4.")
    dys, dxs, xs_list, norms = [], [], [], []
    for pair in pairs:
        x_s, y_s = snapshot(pair["source"], input_format)
        x_d, y_d = snapshot(pair["donor"], input_format)
        if len(x_s) != len(x_d) or len(y_s) != len(y_d):
            raise ValueError("Source and donor widths differ.")
        dys.append([b - a for a, b in zip(y_s, y_d)])
        dxs.append([b - a for a, b in zip(x_s, x_d)])
        xs_list.append(x_s)
        norms.append(math.sqrt(sum(v * v for v in y_s)))
    count = len(pairs)
    dy = [sum(row[i] for row in dys) / count for i in range(len(dys[0]))]
    dx = [sum(row[i] for row in dxs) / count for i in range(len(dxs[0]))]
    ny = math.sqrt(sum(v * v for v in dy))
    nx = math.sqrt(sum(v * v for v in dx))
    if ny == 0 or nx == 0:
        raise ValueError("The mean contrast direction is zero.")
    right = [v / nx for v in dx]
    gains = [sum(r * x for r, x in zip(right, x_s)) for x_s in xs_list]
    gain = sum(gains) / count
    if abs(gain) < 1e-9:
        raise ValueError("The mean contrast input direction is orthogonal to the sources.")
    if gain < 0:
        right = [-v for v in right]
        gain = -gain
    base_norm = sum(norms) / count
    alpha = target_shift * base_norm / gain
    left = [v / ny * alpha for v in dy]
    proposal = {"kind": "mean_hand_contrast", "rank": 1, "left": left, "right": right,
                "lefts": [left], "rights": [right],
                "magnitude": alpha, "target_shift": target_shift, "gain": gain,
                "left_norm": ny, "right_norm": nx, "source_output_norm": base_norm,
                "applied_relative_shift": alpha * gain / base_norm if base_norm else None,
                "pair_count": count}
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (uuid.uuid4().hex + ".proposal.json")
    path.write_text(json.dumps(proposal, allow_nan=False), encoding="utf-8")
    return {"proposal_path": str(path), "rank": 1, "pair_count": count,
            "magnitude": alpha, "gain": gain, "applied_relative_shift": proposal["applied_relative_shift"]}


def route_select(tokens=None, entries=None, adapter_id="1eea8278390cc28ac51103b9", tokens_file=None,
                 entries_file=None):
    """Score a test prompt against library entries by the causal alignment of its state.

    For each entry the test prompt's state is captured at the entry's (layer, position) and
    the cosine between that state and the entry's input direction is measured.  No model
    weights are changed and no optimization runs; the choice is a measured alignment.
    Tokens and entries may also be passed as file paths (comma-separated tokens, library JSON)."""
    if tokens_file is not None:
        tokens = [int(value) for value in
                  Path(tokens_file).read_text(encoding="utf-8").replace("\n", "").split(",") if value.strip()]
    if entries_file is not None:
        entries = json.loads(Path(entries_file).read_text(encoding="utf-8"))
        if isinstance(entries, dict):
            entries = entries.get("entries", [])
    if not isinstance(tokens, list) or not 2 <= len(tokens) <= 8192 or any(
            type(value) is not int or value < 0 for value in tokens):
        raise ValueError("Pass 2-8192 nonnegative token IDs of the test prompt.")
    if not isinstance(entries, list) or not entries or len(entries) > 16:
        raise ValueError("Pass 1-16 library entries.")
    results = []
    for entry in entries:
        layer = entry.get("layer")
        offset = entry.get("offset")
        proposal = entry.get("proposal")
        if type(layer) is not int or type(offset) is not int or offset < 1 or not isinstance(proposal, str):
            raise ValueError("Each entry needs layer, a positive offset and proposal.")
        position = len(tokens) + offset
        max_new = offset + 2
        capture = capture_decode(adapter_id, tokens, layer, position, max_new)
        prefix = capture["input"][:-len(".input.f32")]
        x, _ = load_projection(prefix, "f32")
        document = json.loads(workspace_file(proposal).read_text(encoding="utf-8"))
        right = document["right"]
        gain = sum(r * v for r, v in zip(right, x))
        norm = math.sqrt(sum(v * v for v in x))
        results.append({"name": entry.get("name"), "layer": layer, "position": position,
                        "offset": offset, "gain": gain, "cosine": (gain / norm if norm else None),
                        "proposal": proposal})
    ordered = sorted(results, key=lambda item: item["cosine"] if item["cosine"] is not None else -2,
                     reverse=True)
    return {"best": ordered[0], "ranking": ordered}


def fit_projection_adapter(pairs, protected, input_format, ridge=0.1, protection=10.0, rank=1):
    """Fit measured rows into a rank-r proposal; rank > 1 is the larger adapter path.

    rank 1 reproduces the older rank_one_cpu_proposal; higher ranks keep the same descriptor
    family but store lefts/rights (one row per direction)."""
    if not isinstance(pairs, list) or not 1 <= len(pairs) <= 64 or not isinstance(protected, list) or len(protected) > 64:
        raise ValueError("Pass 1вЂ“64 pairs and at most 64 protected rows.")
    if type(rank) is not int or not 1 <= rank <= 64:
        raise ValueError("rank must be an integer in [1, 64].")

    inputs, deltas = [], []
    for pair in pairs:
        x, y = snapshot(pair["source"], input_format)
        _, donor = snapshot(pair["donor"], input_format)
        if len(y) != len(donor):
            raise ValueError("Source and donor output widths differ.")
        inputs.append(x)
        deltas.append([a - b for a, b in zip(donor, y)])
    result = fit_rank_r(inputs, deltas, [snapshot(ref, input_format)[0] for ref in protected], rank, ridge, protection)
    if result["rank"] == 1:
        result["left"] = result["lefts"][0]
        result["right"] = result["rights"][0]
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (uuid.uuid4().hex + ".proposal.json")
    path.write_text(json.dumps(result, allow_nan=False), encoding="utf-8")
    return {"proposal_path": str(path), "rank": result["rank"],
            **{name: value for name, value in result.items()
               if name not in ("left", "right", "lefts", "rights")}}


def build_projection_program(tensor, program, input_format):
    """Compile a reproducible input-dependent proposal from contrasts or existing factors."""
    import numpy as np
    from gguf_reader import GGUFFile
    if not isinstance(program, dict) or program.get("op") not in {"fit", "compose"}:
        raise ValueError("program.op must be fit or compose")
    if not isinstance(tensor, str) or not re.fullmatch(r"blk\.\d+\.(attn_output|ssm_out)\.weight", tensor):
        raise ValueError("Factored runtime proposals target a QSA or GDN output projection.")
    gguf = GGUFFile(NATIVE)
    target = next((item for item in gguf.tensors if item.name == tensor), None)
    if target is None or len(target.shape) != 2:
        raise ValueError("Projection is absent from the model catalog.")
    input_width, output_width = map(int, target.shape)
    sources = {}

    def remember(path):
        ref = path.relative_to(ROOT).as_posix()
        sources[ref] = hashlib.sha256(path.read_bytes()).hexdigest()
        return ref

    def row(reference):
        path = workspace_file(reference)
        if not path.name.endswith(".before.f32"):
            raise ValueError("Use exact .before.f32 snapshot paths.")
        prefix = path.name.removesuffix(".before.f32")
        input_path = path.with_name(prefix + (".input.f32" if input_format == "f32" else ".input.u16"))
        remember(workspace_file(input_path))
        remember(path)
        x, y = snapshot(path, input_format)
        if len(x) != input_width or len(y) != output_width:
            raise ValueError("Snapshot shape differs from the selected tensor.")
        return x, np.asarray(y)

    if program["op"] == "fit":
        rows, protected = program.get("rows"), program.get("protected", [])
        if not isinstance(rows, list) or not 1 <= len(rows) <= 64 or not isinstance(protected, list) or len(protected) > 64:
            raise ValueError("Fit requires 1вЂ“64 source rows and at most 64 protected rows.")
        inputs, deltas = [], []
        for item in rows:
            x, y = row(item["input"])
            terms = item.get("terms")
            if not isinstance(terms, list) or not 1 <= len(terms) <= 16:
                raise ValueError("Each row requires a weighted target shift from 1вЂ“16 contrast terms.")
            shift = np.zeros_like(y)
            for term in terms:
                _, donor = row(term["snapshot"])
                shift += float(term["scale"]) * (donor - y)
            inputs.append(x)
            deltas.append(shift)
        result = fit_rank_r(inputs, deltas, [row(ref)[0] for ref in protected],
                            program.get("rank", 1), program.get("ridge", 0.1), program.get("protection", 10.0))
    else:
        terms = program.get("terms")
        if not isinstance(terms, list) or not 1 <= len(terms) <= 64:
            raise ValueError("Compose requires a list of {proposal, scale} terms.")
        lefts, rights = [], []
        for term in terms:
            path = workspace_file(term["proposal"])
            ref = remember(path)
            proposal = json.loads(path.read_text(encoding="utf-8"))
            if proposal.get("tensor") != tensor:
                raise ValueError(f"{ref} was not compiled for {tensor}.")
            scale = float(term["scale"])
            lefts.extend((scale * np.asarray(proposal["lefts"])).tolist())
            rights.extend(proposal["rights"])
        if len(lefts) > 64:
            raise ValueError("Combined rank exceeds the runtime limit of 64.")
        result = {"rank": len(lefts), "lefts": lefts, "rights": rights}
    left = np.asarray(result["lefts"], dtype=np.float64)
    right = np.asarray(result["rights"], dtype=np.float64)
    if left.shape != (result["rank"], output_width) or right.shape != (result["rank"], input_width):
        raise ValueError("Proposal factor shapes differ from the selected tensor.")
    if not np.isfinite(left).all() or not np.isfinite(right).all():
        raise ValueError("Proposal has non-finite factors.")
    frobenius = math.sqrt(max(0.0, float(np.sum((left @ left.T) * (right @ right.T)))))
    limit = program.get("max_frobenius")
    if not 0 < frobenius < math.inf or (limit is not None and (not math.isfinite(limit) or frobenius > limit)):
        raise ValueError("Proposal exceeds its declared norm budget or has non-finite factors.")
    result.update(tensor=tensor, program=program, source_sha256=sources, input_format=input_format,
                  frobenius=frobenius, kind="rank_r_cpu_proposal")
    raw = json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError("Serialized proposal exceeds the runtime's current artifact size limit.")
    digest = hashlib.sha256(raw).hexdigest()
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (digest + ".proposal.json")
    temp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
    temp.write_bytes(raw)
    temp.replace(path)
    return {"proposal_path": str(path), "sha256": digest, "tensor": tensor, "rank": result["rank"],
            "frobenius": frobenius, "fit_relative_error": result.get("fit_relative_error"),
            "protected_shift_rms": result.get("protected_shift_rms")}
