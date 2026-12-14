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
NATIVE = Path(os.environ.get("STRATA_SELFEDIT_NATIVE") or ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf")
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
        raise ValueError("Pass 2–8192 nonnegative token IDs, including the final input token.")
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
        raise ValueError("Pass 1–64 projection snapshots.")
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
        raise ValueError("Pass 2–8 {layer, proposal} entries.")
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
        raise ValueError("Pass 2–8192 nonnegative prompt token IDs.")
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
    proposal = {"kind": "hand_contrast", "rank": 1, "left": left, "right": right,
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
        raise ValueError("Pass 2–8192 nonnegative token IDs of the reasoning prefix.")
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
        raise ValueError("Pass 1–64 pairs and at most 64 protected rows.")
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
            raise ValueError("Fit requires 1–64 source rows and at most 64 protected rows.")
        inputs, deltas = [], []
        for item in rows:
            x, y = row(item["input"])
            terms = item.get("terms")
            if not isinstance(terms, list) or not 1 <= len(terms) <= 16:
                raise ValueError("Each row requires a weighted target shift from 1–16 contrast terms.")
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
