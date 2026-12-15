"""Local stdio MCP for hand-authored Qwen output-projection experiments."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import threading
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
PORTABLE = ROOT.parent
EVALUATION_GUIDE = (ROOT / "EVALUATION.md").as_posix()
# The trunk the offline catalog reads.  Both models share tensor names, shapes and tokenizer bytes, so only the
# quantization differs - reading the wrong file would still answer, with another model's weights.  Point this at
# the trunk the resident engine loaded (STRATA_SELFEDIT_NATIVE) when it is not the Qwen4 one.
sys.path.insert(0, str(PORTABLE / "Strata/runtime/bin/tools"))
from gguf_reader import GGUFFile
from trials_runner import MAX_TEST_OUTPUT_TOKENS, SUPPORTED_DRIVERS, SUPPORTED_GRADERS, leg_artifact
from projection_tools import (PLE, native_model, analyze_projection_weights, answer_margin, apply_factored_live,
                              apply_factored_multi, build_projection_program, measure_weight_slice,
                              capture_decode, contrast_proposal, fit_projection_adapter, mean_contrast, route_select,
                              causal_site_scan, paired_contrast_stats, preflight_falsify,
                              compile_wsp_adapter, score_sequence_logprobs,
                              start_circuit_diagnostic, start_factored_trial, start_projection_diagnostic,
                              workspace_file)

# Resolved at call time: a frozen import-time path reports another model's weights as this model's.
def model_path():
    return native_model()


MODEL = model_path()

CATALOG = None
MAX_REQUEST = 256 * 1024
ID = re.compile(r"[0-9a-f]{24}")
HOOK = "Use submit_trial to verify the configured Strata lease engine and the applied adapter on each request."
def _live_server(candidates):
    """Pick the first engine that answers /health, so tools follow the live instance."""
    for url in candidates:
        try:
            with urlopen(url.rstrip("/") + "/health", timeout=0.4) as response:
                response.read(1)
            return url
        except Exception:
            continue
    return candidates[0]


def trial_server():
    """Resolve the live engine per call, so a port change (8082 <-> 8083) is followed without an MCP restart."""
    return os.environ.get("STRATA_TRIAL_SERVER") or _live_server(["http://127.0.0.1:8083", "http://127.0.0.1:8082"])


TRIAL_SERVER = trial_server()


def resolve_runtime_identity(endpoint=None, expected_trunk=None):
    """P0.1 single identity source: one immutable runtime snapshot from live /v1/status.

    Additive accessor; MODEL/NATIVE globals are kept for old import-tests but production
    callers should use this. Truth is /status + model manifest, not leader.json as a path
    source; expected_trunk (STRATA_SELFEDIT_NATIVE) is a requirement, mismatch raises.
    """
    from runtime_identity import resolve_runtime as _resolve
    ep = endpoint or trial_server()

    def _reader(url):
        with urlopen(url.rstrip("/") + "/v1/status", timeout=3) as response:
            return json.loads(response.read())

    return _resolve(ep, _reader, expected_trunk)


def engine_layer(server=None):
    """The layer the resident engine actually captures, from the lease capabilities.

    The GGUF catalog lists ten editable attn_output layers; the lease engine captures exactly
    one. Building an activation set or a direction against the catalog's first layer is what
    made probe_activations(layer 3) incompatible with a layer-23 lease.
    """
    url = (server or TRIAL_SERVER).rstrip("/") + "/v1/adapter-leases/capabilities"
    try:
        with urlopen(url, timeout=3) as response:
            payload = json.loads(response.read())
    except Exception:
        return None
    value = payload.get("engine_layer") if isinstance(payload, dict) else None
    return value if type(value) is int else None


JOBS_ROOT = ROOT / "trials" / "jobs"


def _job_path(job_id):
    if not re.fullmatch(r"[0-9a-f]{32}", str(job_id)):
        raise ValueError("job_id must be 32 hex characters.")
    return JOBS_ROOT / (str(job_id) + ".json")


def _write_job(job_id, payload):
    JOBS_ROOT.mkdir(parents=True, exist_ok=True)
    path = _job_path(job_id)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, default=str), encoding="utf-8")
    os.replace(temporary, path)


def _read_job(job_id):
    path = _job_path(job_id)
    if not path.is_file():
        raise ValueError(f"unknown job {job_id!r}")
    return json.loads(path.read_text(encoding="utf-8"))


def start_job(kind, target, kwargs, wait_seconds=0, note=None):
    """Run one long measurement off the request thread; the MCP client times out at 60 s.

    With wait_seconds > 0 the call waits that long (capped below the client timeout) and
    returns the finished result inline when it lands in time.
    """
    job_id = uuid.uuid4().hex
    _write_job(job_id, {"job_id": job_id, "kind": kind, "status": "running",
                        "started": time.time(), "args": {k: v for k, v in kwargs.items() if v is not None},
                        "note": note})
    finished = {}

    def runner():
        payload = {"job_id": job_id, "kind": kind, "started": time.time(), "args": kwargs}
        try:
            payload["result"] = target(**kwargs)
            payload["status"] = "done"
        except BaseException as exc:                                  # noqa: BLE001 - reported to the caller
            payload["status"] = "error"
            payload["error"] = f"{type(exc).__name__}: {exc}"
        payload["finished"] = time.time()
        payload.pop("args", None)
        finished.update(payload)
        _write_job(job_id, payload)

    thread = threading.Thread(target=runner, daemon=True, name=f"job-{kind}")
    thread.start()
    if wait_seconds:
        thread.join(min(float(wait_seconds), 50.0))
        if finished:
            return finished
    status = _read_job(job_id)
    status["elapsed_s"] = round(time.time() - status["started"], 1)
    status["poll"] = "job_status"
    return status


def job_status(job_id):
    """Progress and result of a background measurement started by quick_eval or prefix_test."""
    payload = _read_job(job_id)
    if payload.get("status") == "running":
        payload["elapsed_s"] = round(time.time() - payload["started"], 1)
    return payload


REMEDIES = (
    ("no prompt cache",
     "the resident engine runs with --prompt-cache; projection and factored diagnostics need an engine "
     "started without it — lease-server/config-b-8084-factored.json is that config (port 8084)"),
    ("not configured at server startup",
     "factored slots come from STRATA_FACTORED_ADAPTER_FILE at startup; add it to the launcher env and "
     "restart the engine"),
    ("captured layer",
     "the adapter targets a layer the engine did not capture; rebuild it for blk.<engine_layer>.attn_output.weight"),
)


def run_status(run_id):
    """Outcome of a projection/circuit diagnostic run: result JSON inline plus the log tail."""
    if not re.fullmatch(r"[0-9a-f]{32}", str(run_id)):
        raise ValueError("run_id must be 32 hex characters.")
    work = ROOT / "trials" / "projection" / str(run_id)
    log = ROOT.parent / "logs" / "selfedit" / "probe" / (str(run_id) + ".log")
    if not work.is_dir() and not log.is_file():
        raise ValueError(f"unknown run {run_id!r}")
    report = {"run_id": run_id, "dir": str(work)}
    result_path = work / "output" / "result.json"
    report["result_path"] = str(result_path)
    if result_path.is_file():
        try:
            report["result"] = json.loads(result_path.read_text(encoding="utf-8"))
        except ValueError:
            report["result_preview"] = result_path.read_text(encoding="utf-8", errors="replace")[:8000]
    if log.is_file():
        text = log.read_text(encoding="utf-8", errors="replace")
        report["log_path"] = str(log)
        report["log_tail"] = text[-4000:]
        report["log_bytes"] = log.stat().st_size
    report["done"] = result_path.is_file()
    if not report["done"] and "Traceback (most recent call last)" in report.get("log_tail",""):
        report.update(done=True,failed=True,error=report["log_tail"].strip().splitlines()[-1])
        if "bound adapter identity" in report["error"]:
            report["next"]="Use build_projection_program with tensor, pack_factored_adapter and submit_trial. Never bind a candidate to the editor."
    if not report["done"]:
        report["note"] = "still running or failed before writing result.json; read log_tail"
    haystack = (report.get("log_tail") or "") + (report.get("result_preview") or "")
    hints = [text for needle, text in REMEDIES if needle in haystack]
    if hints:
        report["hint"] = hints
    return report


def engine_info():
    """What the resident engine captures and accepts right now, plus every editable layer."""
    report = {"server": TRIAL_SERVER}
    for key, path in (("health", "/health"), ("capabilities", "/v1/adapter-leases/capabilities")):
        try:
            with urlopen(TRIAL_SERVER.rstrip("/") + path, timeout=3) as response:
                report[key] = json.loads(response.read())
        except Exception as exc:                      # noqa: BLE001 - reported, not raised
            report[key + "_error"] = f"{type(exc).__name__}: {exc}"
    capabilities = report.get("capabilities") or {}
    report["layer"] = capabilities.get("engine_layer")
    report["width"] = capabilities.get("engine_width")
    report["editable_layers"] = [row["layer"] for row in list_editable_tensors()["editable"]]
    report["factored_slots"] = capabilities.get("factored_slots")
    report["diagnostic_scratch"] = capabilities.get("diagnostic_scratch")
    report["note"] = "Use diagnostic_points for tensor shapes and actual live slot ranks."
    return report


CACHE_FLAGS = {"--prompt-cache", "--conversation-cache-mib", "--conversation-cache-min-free-mib",
               "--conversation-cache-min-tokens", "--conversation-cache-slots", "--conversation-spill-mib"}


def _without_cache(args):
    """Drop the prompt/conversation cache switches: diagnostics and factored edits refuse them."""
    kept, skip_value = [], False
    for token in args:
        if skip_value:
            skip_value = False
            continue
        if token in CACHE_FLAGS:
            skip_value = True
            continue
        if token == "--prompt-cache-tail":
            continue
        kept.append(token)
    return kept


def _set_flag(args, flag, value):
    if flag in args:
        args[args.index(flag) + 1] = str(value)
    else:
        args.extend([flag, str(value)])
    return args


def prepare_engine(layer, port=8085, factored_layers=None, prompt_cache=True, max_context=None, factored_rank=4):
    """Write a lease-server config for ANY editable layer, with optional factored slots.

    The engine captures one layer per process, so an adapter built for another layer needs its own
    start. This produces the config, the startup file, a launcher, and the exact command — it does
    not start anything, because only one model fits on the GPU.
    """
    tensors = list_editable_tensors()
    editable = {row["layer"]: row for row in tensors["editable"]}
    points = {row["layer"]: row for row in tensors["factored_targets"]}
    if type(factored_rank) is not int or not 1 <= factored_rank <= 64:
        raise ValueError("factored_rank must be in [1, 64].")
    if type(layer) is not int or layer not in editable:
        raise ValueError(f"layer {layer!r} is not editable; pick one of {sorted(editable)}")
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError("port must be an integer in [1024, 65535]")
    factored = sorted(points) if factored_layers == "all" else (factored_layers or [])
    if (not isinstance(factored, list) or not all(type(entry) is int and entry in points for entry in factored) or
            len(factored) != len(set(factored))):
        raise ValueError(f"factored_layers must contain distinct layers from {sorted(points)}, or 'all'.")
    width = editable[layer]["output_dim"]

    startup = ROOT / "lease-server" / "b" / f"startup-l{layer}.cfg"
    startup.parent.mkdir(parents=True, exist_ok=True)
    startup.write_text(f"{layer} {width} 0\n" + " ".join(["1"] + ["0"] * (width - 1)) + "\n",
                       encoding="ascii")

    # The template must carry the resident trunk: the old config-b file points at Qwen4-35B-A3B-trunk40,
    # so a prepared engine measured another model's weights while leader.json names Swift.
    template = os.environ.get("STRATA_ENGINE_TEMPLATE") or next(
        (path for path in (ROOT / "lease-server" / "config-swift-l23-p8083.json",
                           ROOT / "lease-server" / "config-b-8083-fast-512k-kv.json") if path.is_file()), None)
    if template is None:
        raise RuntimeError("no lease-server config template found; set STRATA_ENGINE_TEMPLATE")
    base = json.loads(template.read_text(encoding="utf-8-sig"))
    base["port"] = port
    base["log"] = str(PORTABLE / "logs" / "selfedit" / f"lease-l{layer}-{port}" / "engine.log")
    env = base.setdefault("env", {})
    env["STRATA_SELFEDIT_FILE"] = str(startup)
    args = base.get("args", [])
    if not prompt_cache:
        args = _set_flag(_without_cache(args), "--prompt-cache", 0)
    if max_context is not None:
        if type(max_context) is not int or not 4096 <= max_context <= 1048576:
            raise ValueError("max_context must be an integer in [4096, 1048576]")
        args = _set_flag(args, "--max-context", max_context)
    base["args"] = args

    if factored:
        base["exe"] = str(ROOT / "strata-test-build" / "diagnostics-hot" / "strata.exe")
        factors = ROOT / "lease-server" / f"factored-p{port}.cfg"
        def zero_factor(dimension):
            path = factors.parent / f"zero-{factored_rank}-{dimension}.f32"
            if not path.is_file():
                path.write_bytes(bytes(dimension * factored_rank * 4))
            return path.as_posix()
        factors.write_text("".join(
            f"{entry} {factored_rank} {zero_factor(points[entry]['output_dim'])}"
            f" {zero_factor(points[entry]['input_dim'])}\n"
            for entry in factored), encoding="utf-8")
        env["STRATA_FACTORED_ADAPTER_FILE"] = str(factors)
    else:
        env.pop("STRATA_FACTORED_ADAPTER_FILE", None)

    config_path = ROOT / "lease-server" / f"config-l{layer}-p{port}.json"
    config_path.write_text(json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    python = PORTABLE / "Strata" / "runtime" / "bin" / "python" / "python.exe"
    workdir = PORTABLE / "Strata" / "runtime" / "bin"
    command = (f'"{python}" -u serve/server.py --engine strata --config "{config_path}" '
               f'--host 127.0.0.1 --port {port}')
    launcher = ROOT / f"start-lease-server-l{layer}-p{port}.ps1"
    launcher.write_text(
        "# generated by prepare_engine\n"
        "$ErrorActionPreference = \"Stop\"\n"
        f"$Root = \"{PORTABLE.as_posix()}\"\n"
        f"$Log = \"{PORTABLE.as_posix()}/logs/selfedit/lease-l{layer}-{port}\"\n"
        "New-Item -ItemType Directory -Force -Path $Log | Out-Null\n"
        "$env:STRATA_SELFEDIT_LEASE = \"1\"\n"
        "$env:STRATA_SELFEDIT_HOT = \"1\"\n"
        f"$env:STRATA_SELFEDIT_ROOT = \"{ROOT.as_posix()}\"\n"
        f"$python = \"{python.as_posix()}\"\n"
        "$arguments = @(\"-u\", \"serve/server.py\", \"--engine\", \"strata\",\n"
        f"               \"--config\", \"{config_path.as_posix()}\",\n"
        f"               \"--host\", \"127.0.0.1\", \"--port\", \"{port}\")\n"
        "Start-Process -FilePath $python -ArgumentList $arguments `\n"
        f"    -WorkingDirectory \"{workdir.as_posix()}\" -WindowStyle Hidden `\n"
        "    -RedirectStandardOutput \"$Log/server.out.log\" -RedirectStandardError \"$Log/server.err.log\"\n"
        f"Write-Host \"lease server for layer {layer} starting on {port}; logs: $Log\"\n",
        encoding="utf-8")
    return {"config": str(config_path), "startup": str(startup), "launcher": str(launcher),
            "port": port, "layer": layer, "factored_layers": factored, "factored_rank": factored_rank,
            "factored_parameter_bytes": sum((points[item]["input_dim"] + points[item]["output_dim"]) *
                                            factored_rank * 4 for item in factored),
            "prompt_cache": prompt_cache,
            "command": command, "cwd": str(workdir),
            "env": {"STRATA_SELFEDIT_LEASE": "1", "STRATA_SELFEDIT_HOT": "1",
                    "STRATA_SELFEDIT_ROOT": str(ROOT)},
            "note": "one model per GPU: stop the resident lease server before starting this one"}


def read_artifact(path, max_chars=20000, tail=False, offset=0):
    """Read one file inside SelfEditMCP: result JSON, logs, proposals, prompt token files."""
    target = Path(path)
    if not target.is_absolute():
        target = ROOT / target
    file = target.resolve()
    if not file.is_relative_to(ROOT.resolve()):
        raise ValueError("path must be inside SelfEditMCP")
    if file.is_dir():
        raise ValueError("that is a directory; pass a file. Entries: %s"
                         % ", ".join(sorted(entry.name for entry in file.iterdir())[:12]))
    if not file.is_file():
        raise ValueError(f"not a file: {path}")
    size = file.stat().st_size
    if file.suffix.lower() in {".f32", ".u16", ".bin", ".gguf"}:
        return {"path": str(file), "bytes": size, "binary": True,
                "note": "binary snapshot; feed it to fit_projection_adapter / analyze_projection_weights"}
    text = file.read_bytes().decode("utf-8", "replace")
    limit = max(200, min(int(max_chars), 200000))
    if type(offset) is not int or offset < 0 or (tail and offset):
        raise ValueError("offset must be non-negative and cannot be combined with tail")
    start = max(0, len(text) - limit) if tail else offset
    chunk = text[start:start + limit]
    return {"path": str(file), "bytes": size, "chars": len(text),
            "truncated": len(text) > len(chunk), "content": chunk, "offset": start,
            "next_offset": start + len(chunk) if start + len(chunk) < len(text) else None}

TRIAL_MODEL = os.environ.get("STRATA_TRIAL_MODEL", "qwen4-35b-a3b-q4km")
TRIAL_PROTOCOL = "strata.selfedit.trial.v1"
DRIVERS = set(SUPPORTED_DRIVERS)
GRADERS = set(SUPPORTED_GRADERS)


def catalog():
    global CATALOG
    if CATALOG is None:
        CATALOG = {t.name: t for t in GGUFFile(MODEL).tensors if len(t.shape) == 2}
    return CATALOG


def encode(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":"))


def record(kind, payload):
    raw = encode(payload)
    key = hashlib.sha256(raw.encode()).hexdigest()[:24]
    path = ROOT / kind / (key + ".json")
    if not path.exists():
        temp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
        temp.write_text(raw + "\n", encoding="utf-8")
        temp.replace(path)
    return key


def load(kind, key):
    if not isinstance(key, str) or not ID.fullmatch(key):
        raise ValueError("Invalid record ID.")
    return json.loads((ROOT / kind / (key + ".json")).read_text(encoding="utf-8"))


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Expected a finite number.")
    return float(value)


def tensors(prefix, source="trunk", include_experts=False):
    if not isinstance(prefix, str) or len(prefix) > 160:
        raise ValueError("Invalid tensor prefix.")
    if source == "trunk":
        rows = GGUFFile(MODEL).tensors if include_experts else catalog().values()
    elif source == "ple":
        rows = GGUFFile(PLE).tensors
    else:
        raise ValueError("source must be trunk or ple")
    return [{"tensor": t.name, "input_dim": t.shape[0], "output_dim": t.shape[1], "quant": t.type_name,
             **({"experts": t.shape[2]} if len(t.shape) == 3 else {})}
            for t in rows if t.name.startswith(prefix) and (len(t.shape) == 2 or
                                                           (include_experts and len(t.shape) == 3))][:80]


def write_adapter(tensor, alpha, direction, hypothesis, parent=None, allow_any_layer=False):
    if not isinstance(tensor, str) or tensor not in catalog():
        raise ValueError("Unknown or non-matrix GGUF tensor.")
    # A layer mismatch stays silent until request time (HTTP 500, the trial leg is void), so it is
    # refused by default — but never forbidden: an offline adapter for another layer is a real
    # artifact. Build it with allow_any_layer=True and start an engine on that layer to use it.
    live = engine_layer()
    block = re.match(r"blk\.(\d+)\.", tensor)
    warnings = []
    if live is not None and block and int(block.group(1)) != live:
        if not (allow_any_layer or os.environ.get("SELFEDIT_ALLOW_ANY_LAYER")):
            raise ValueError(f"{tensor} targets layer {int(block.group(1))}; the resident engine captured layer {live}. "
                             f"Pass allow_any_layer=True to build it anyway (usable once an engine runs on that layer, "
                             f"see prepare_engine), or use blk.{live}.attn_output.weight now.")
        warnings.append(f"{tensor} targets layer {int(block.group(1))}, the resident engine captured layer {live}; "
                        f"this adapter is offline until an engine runs on layer {int(block.group(1))}.")
    alpha = number(alpha)
    if abs(alpha) > 20:
        raise ValueError("alpha must be in [-20, 20].")
    if not isinstance(hypothesis, str) or not hypothesis.strip() or len(hypothesis) > 2000:
        raise ValueError("Provide a hypothesis of 1–2000 characters.")
    if parent is not None:
        load("adapters", parent)
    output_dim = catalog()[tensor].shape[1]
    if not isinstance(direction, list) or not 1 <= len(direction) <= output_dim:
        raise ValueError("Supply at least one [output_index, coefficient].")
    coordinates = {}
    for pair in direction:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Each direction entry must be [index, coefficient].")
        index, value = pair
        if type(index) is not int or not 0 <= index < output_dim or index in coordinates:
            raise ValueError("Index is out of bounds or repeated.")
        coefficient = number(value)
        if abs(coefficient) > 1e6:
            raise ValueError("Coefficient exceeds the supported range.")
        if coefficient:
            coordinates[index] = coefficient
        else:
            raise ValueError("Omit zero coefficients.")
    norm = math.hypot(*coordinates.values())
    if not norm:
        raise ValueError("Direction must be nonzero.")
    artifact = {
        "format": "strata.output-projection.rank1.v1",
        "model": MODEL.name,
        "tensor": tensor,
        "output_dim": output_dim,
        "alpha": alpha,
        "unit_direction": [[i, coordinates[i] / norm] for i in sorted(coordinates)],
        "parent": parent,
        "hypothesis": hypothesis.strip(),
    }
    return {"adapter_id": record("adapters", artifact), "runtime": HOOK,
            "nonzero_coordinates": len(coordinates),
            **({"warnings": warnings} if warnings else {})}


def pack_factored_adapter(entries, hypothesis, parent=None, drop_tensors=None, drop_legacy=False):
    """Freeze fitted factors in a content-addressed runnable overlay, extending its parent."""
    if (not isinstance(entries, list) or (not entries and not drop_tensors and not drop_legacy) or
            not isinstance(hypothesis, str) or not hypothesis.strip()):
        raise ValueError("Provide projection entries and a testable hypothesis.")
    if len(hypothesis) > 2000:
        raise ValueError("Keep the hypothesis within 2000 characters.")
    store = ROOT / "adapters" / "factors"
    store.mkdir(exist_ok=True)
    inherited = {}
    rank1_base = None
    if parent is not None:
        previous = load("adapters", parent)
        if previous.get("model") != MODEL.name:
            raise ValueError("Parent belongs to another trunk")
        if previous.get("format") == "strata.output-projection.factored.v1":
            inherited = {item["tensor"]: item for item in previous["components"]}
            rank1_base = previous.get("rank1_base")
        elif previous.get("format") == "strata.output-projection.rank1.v1":
            rank1_base = parent
        else:
            raise ValueError("Unsupported parent adapter format.")
    if drop_legacy:
        if rank1_base is None:
            raise ValueError("No inherited legacy direction to ablate.")
        rank1_base = None
    if drop_tensors:
        if (not isinstance(drop_tensors, list) or any(not isinstance(tensor, str) or tensor not in inherited
                                                     for tensor in drop_tensors) or
                len(set(drop_tensors)) != len(drop_tensors)):
            raise ValueError("drop_tensors must identify inherited factored components.")
        for tensor in drop_tensors:
            del inherited[tensor]

    def store_factor(data):
        digest = hashlib.sha256(data).hexdigest()
        path = store / (digest + ".f32")
        if not path.exists():
            tmp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
            tmp.write_bytes(data)
            tmp.replace(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("A stored factor does not match its digest.")
        return digest

    def prior_factor(digest):
        if not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("Invalid inherited factor digest.")
        data = (store / (digest + ".f32")).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("An inherited factor has changed.")
        return data

    points = {row["tensor"]: row for row in list_editable_tensors()["factored_targets"]}
    touched = set()
    for entry in entries:
        proposal_path = workspace_file(entry["proposal"])
        if proposal_path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError("Factor proposal exceeds the size limit.")
        raw = proposal_path.read_bytes()
        proposal = json.loads(raw)
        tensor = proposal.get("tensor")
        if tensor not in points or tensor in touched:
            raise ValueError("Each proposal must name a unique supported attention or GDN output tensor.")
        touched.add(tensor)
        point = points[tensor]
        rank = proposal.get("rank")
        if type(rank) is not int or not 1 <= rank <= 64:
            raise ValueError("Factor rank is outside the runtime envelope.")
        scale = number(entry.get("scale", 1.0))
        if not scale:
            raise ValueError("Use drop_tensors for component ablation.")
        old = inherited.get(tensor)
        total_rank = rank + (old["rank"] if old else 0)
        if total_rank > 64:
            raise ValueError("Combined rank exceeds the runtime envelope. Compile a reduced proposal first.")
        component = {"tensor": tensor, "layer": point["layer"], "input_dim": point["input_dim"],
                     "output_dim": point["output_dim"], "rank": total_rank,
                     "proposal_sha256": hashlib.sha256(raw).hexdigest(),
                     "proposal_ref": proposal_path.relative_to(ROOT).as_posix(), "scale": scale}
        # Per-generation gates: a slot carries one mode, so an inherited gate may only be extended by a
        # child with the same mode; the detector rows and thresholds are concatenated, never replaced.
        child_gate = proposal.get("gate_sha256")
        if not child_gate and proposal.get("gate"):
            # A proposal may carry the detector inline; normalise it here so the kernel always sees a unit gate.
            import math as _math
            rows = proposal["gate"]
            if not isinstance(rows, list) or len(rows) != rank or any(len(row) != point["input_dim"] for row in rows):
                raise ValueError(f"{tensor}: gate factor must have one unit-length row of input_dim per rank.")
            packed = []
            for row in rows:
                norm = _math.sqrt(sum(float(value) ** 2 for value in row))
                if norm <= 0:
                    raise ValueError(f"{tensor}: zero-norm gate detector carries no trigger.")
                packed.extend(float(value) / norm for value in row)
            child_gate = store_factor(struct.pack(f"<{rank * point['input_dim']}f", *packed))
        if child_gate:
            child_mode = proposal.get("gate_mode", "relu_cos")
            child_mode = {"always": 0, "relu_cos": 1, "step": 2}.get(child_mode, child_mode)
            child_limits = proposal.get("thresholds")
            if type(child_mode) is not int or not 0 <= child_mode <= 2:
                raise ValueError(f"{tensor}: gate mode must be always/relu_cos/step or 0..2.")
            # Mode always ignores the detector, so a threshold list is only required for the gated modes.
            if child_mode != 0 and (not isinstance(child_limits, list) or len(child_limits) != rank):
                raise ValueError(f"{tensor}: gated component needs one threshold per rank.")
            if old and old.get("gate_sha256") and old["gate_mode"] != child_mode:
                raise ValueError(f"{tensor}: inherited gate uses mode {old['gate_mode']}, child asks for {child_mode}.")
            gate_data = prior_factor(old["gate_sha256"]) if old and old.get("gate_sha256") else b""
            gate_data += prior_factor(child_gate)
            component["gate_sha256"] = store_factor(gate_data)
            limits = list((old or {}).get("thresholds") or []) + [float(value) for value in (child_limits or [])]
            component["thresholds"] = limits
            component["gate_mode"] = child_mode
            component["preserve_norm"] = bool(proposal.get("preserve_norm", False)) or bool((old or {}).get("preserve_norm"))
        for side, dim, strength in (("left", point["output_dim"], scale), ("right", point["input_dim"], 1.0)):
            rows = proposal.get(side + "s")
            if rows is None and side in proposal:
                # contrast_proposal emits the singular rank-1 form; accept it instead of rejecting a valid edit.
                rows = [proposal[side]] if rank == 1 else None
            if not isinstance(rows, list) or len(rows) != rank or any(len(row) != dim for row in rows):
                raise ValueError(f"{tensor}: {side} factor does not match its declared shape.")
            data = struct.pack(f"<{rank * dim}f", *(number(value) * strength for row in rows for value in row))
            if old:
                data = prior_factor(old[side + "_sha256"]) + data
            component[side + "_sha256"] = store_factor(data)
        inherited[tensor] = component
    if not inherited:
        raise ValueError("No factored components remain. Use the existing bare or legacy adapter as the control.")
    artifact = {"format": "strata.output-projection.factored.v1", "model": MODEL.name, "parent": parent,
                "hypothesis": hypothesis.strip(), "rank1_base": rank1_base,
                "components": sorted(inherited.values(), key=lambda item: item["layer"])}
    return {"adapter_id": record("adapters", artifact), "parent": parent,
            "components": [{"tensor": item["tensor"], "rank": item["rank"]} for item in artifact["components"]]}


def analytic_probe(adapter_id, outputs):
    artifact = load("adapters", adapter_id)
    width = artifact["output_dim"]
    # A flat list of floats is ONE captured output; a list of lists is several. The old check
    # read a single 2048-float vector as "2048 outputs" and rejected it with "Provide 1-16".
    if isinstance(outputs, list) and outputs and all(
            type(value) in (int, float) and not isinstance(value, bool) for value in outputs):
        outputs = [outputs]
    if not isinstance(outputs, list) or not 1 <= len(outputs) <= 16:
        raise ValueError("Provide 1–16 captured projection outputs, each a list of %d floats "
                         "(one flat vector of %d floats is also accepted)." % (width, width))
    direction = artifact["unit_direction"]
    result = []
    for vector in outputs:
        if not isinstance(vector, list) or len(vector) != width:
            raise ValueError("Captured output has %s values, the adapter expects %d: pass the "
                             "projection output captured by capture_decode at the adapter's layer."
                             % (len(vector) if isinstance(vector, list) else "no", width))
        vector = [number(value) for value in vector]
        before = math.fsum(vector[i] * u for i, u in direction)
        result.append({"component_before": before,
                       "component_after": (1 - artifact["alpha"]) * before,
                       "delta_l2": abs(artifact["alpha"] * before)})
    return {"kind": "analytic_only", "model_execution": False, "result": result}


EDITABLE = "attn_output.weight"
ACT_ROOT = ROOT / "activations"


def list_editable_tensors():
    """The matrices the SelfEdit engine can actually hook, from the GGUF catalog."""
    rows, factored_targets = [], []
    for name, tensor in catalog().items():
        match = re.fullmatch(r"blk\.(\d+)\.(attn_output|ssm_out)\.weight", name)
        if not match:
            continue
        shape = tensor.shape
        layer = int(name.split(".")[1]) if name.startswith("blk.") else None
        row = {"tensor": name, "input_dim": int(shape[0]), "output_dim": int(shape[1]), "layer": layer}
        factored_targets.append(row)
        if name.endswith(EDITABLE):
            rows.append(row)
    return {"editable": rows, "factored_targets": factored_targets,
            "note": "Only legacy make_direction is single-site. Use factored_targets with live slots, "
                    "build_projection_program and pack_factored_adapter for simultaneous QSA and GDN edits."}


def diagnostic_points(layer=None, cursor=0, limit=40):
    """Report measurement and intervention capabilities separately for each model tensor."""
    info = engine_info()
    capabilities = info.get("capabilities") or {}
    slots, targets = capabilities.get("factored_slots") or {}, list_editable_tensors()["factored_targets"]
    module_points = {"attn_q": "qsa_query", "attn_k": "qsa_key", "attn_v": "qsa_value",
                     "attn_qkv": "gdn_qkv", "attn_gate": "gdn_gate", "ffn_down_shexp": "moe_shared_output"}
    for name, tensor in catalog().items():
        match = re.fullmatch(r"blk\.(\d+)\.([a-z_]+)\.weight", name)
        if match and match[2] in module_points:
            targets.append({"tensor": name, "layer": int(match[1]), "input_dim": int(tensor.shape[0]),
                            "output_dim": int(tensor.shape[1]), "capture": module_points[match[2]]})
    result = []
    for point in sorted(targets, key=lambda row: (row["layer"], row["tensor"])):
        if layer is not None and layer != point["layer"]:
            continue
        is_output = "capture" not in point
        operation = point.get("capture") or ("ssm_output" if ".ssm_out." in point["tensor"] else "qsa_output")
        result.append(dict(point, capture=operation, capture_phase="prefill",
                           interventions=["self", "donor", "rank1"],
                           decode_capture=is_output,
                           live_rank=(slots.get(str(point["layer"])) or {}).get("rank") if is_output else None))
    for point in targets:
        if "capture" in point or (layer is not None and layer != point["layer"]):
            continue
        operations = ["moe_router_logits", "moe_route"]
        if ".ssm_out." in point["tensor"]:
            operations.extend(["gdn_before", "gdn_after"])
        for operation in operations:
            result.append({"layer": point["layer"], "capture": operation, "capture_phase": "prefill",
                           "interventions": [] if operation == "moe_route" else ["self", "donor"],
                           "live_rank": None})
    cursor, limit = max(0, int(cursor)), max(1, min(100, int(limit)))
    page = result[cursor:cursor + limit]
    counts = {}
    for row in result:
        counts[row["capture"]] = counts.get(row["capture"], 0) + 1
    return {"server": info["server"], "points": page, "counts": counts, "live_capabilities": capabilities,
            "next_cursor": cursor + len(page) if cursor + len(page) < len(result) else None,
            "note": "The catalog describes the source build. Live rank comes from the resident engine's attestation."}


def _probe_chat(prompt, prefix, adapter_id, max_tokens):
    headers = {"Content-Type": "application/json", "X-Strata-Proj-Dump": str(prefix).replace("\\", "/"),
               "X-Strata-SelfEdit-Trial": "1", "X-Strata-Adapter": adapter_id or "off"}
    body = {"model": TRIAL_MODEL, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": int(max_tokens), "temperature": 0.0}
    if int(max_tokens) > 8:
        body["reasoning_budget_tokens"] = max(256, int(max_tokens) - 300)
    request = Request(TRIAL_SERVER.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(),
                      headers, method="POST")
    try:
        with urlopen(request, timeout=int(os.environ.get("SELFEDIT_PROBE_TIMEOUT", "900"))) as response:
            return json.loads(response.read())
    except HTTPError as exc:
        raise ValueError(f"activation request failed: HTTP {exc.code} {exc.read()[:300]!r}")
    except URLError as exc:
        raise ValueError(f"activation request failed: {exc}")


def probe_activations(prompts, label, adapter_id=None, max_tokens=1, tensor=None):
    """CAA-style collection: the mean pre-edit output of the editable layer for each prompt.

    The engine accumulates every row of the request's prefill into one 2048-float mean (it needs
    STRATA_SELFEDIT_PROBE_MEAN=1).  The artifacts are stored content-addressed; feed their ids to
    make_direction."""
    if (not isinstance(prompts, list) or not prompts or len(prompts) > 64
            or not all(isinstance(prompt, str) and prompt.strip() for prompt in prompts)):
        raise ValueError("prompts must be a non-empty list of up to 64 non-empty strings")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", str(label)):
        raise ValueError("label must be 1-40 characters of letters, digits, _ . -")
    if adapter_id is not None:
        load("adapters", adapter_id)
    editable = list_editable_tensors()["editable"]
    if not editable:
        raise ValueError("the GGUF catalog has no attn_output tensor to probe")
    # The lease engine captures exactly one layer. The catalog lists ten editable attn_output
    # layers, so the tensor must follow the ENGINE, not catalog order: ask the lease server which
    # layer it holds (engine_layer), then SELFEDIT_TENSOR, then an explicit tensor argument.
    wanted = tensor or os.environ.get("SELFEDIT_TENSOR")
    chosen = next((row for row in editable if row["tensor"] == wanted), None) if wanted else None
    if wanted and chosen is None:
        raise ValueError(f"{wanted} is not one of the editable tensors")
    if chosen is None:
        live = engine_layer()
        if live is not None:
            chosen = next((row for row in editable if row["layer"] == live), None)
            if chosen is None:
                raise ValueError(f"the engine captures layer {live}, which is not an editable "
                                 f"attn_output layer; set tensor explicitly")
    chosen = chosen or editable[0]
    tensor, width, layer = chosen["tensor"], chosen["output_dim"], chosen["layer"]
    raw = ACT_ROOT / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    ids, norms = [], []
    for prompt in prompts:
        prefix = raw / (str(label) + "-" + uuid.uuid4().hex[:12])
        _probe_chat(prompt, prefix, adapter_id, max_tokens)
        path = Path(str(prefix) + ".mean.f32")
        if not path.is_file():
            raise ValueError("the engine did not write the activation mean: set STRATA_SELFEDIT_PROBE_MEAN=1 "
                             "and restart the lease server with the rebuilt engine")
        values = list(struct.unpack("<%df" % (path.stat().st_size // 4), path.read_bytes()))
        if len(values) != width:
            raise ValueError(f"the engine wrote {len(values)} floats, expected {width}")
        norm = math.sqrt(sum(value * value for value in values))
        artifact = {"kind": "activation_mean", "format": "strata.activation.mean.v1", "model": TRIAL_MODEL,
                    "tensor": tensor, "layer": layer, "width": width, "label": str(label),
                    "prompt": prompt, "adapter_id": adapter_id, "norm": norm, "mean": values}
        ids.append(record("activations", artifact))
        norms.append(norm)
    return {"label": str(label), "activation_ids": ids, "tensor": tensor, "layer": layer, "width": width,
            "count": len(ids), "mean_norm": round(sum(norms) / len(norms), 6)}


def make_direction(positive_ids, negative_ids, alpha=-1.0, hypothesis=None, tensor=None,
                   allow_any_layer=False):
    """u = normalize(mean(positive) - mean(negative)); write it as a rank-one adapter.

    The kernel is y' = y - alpha * u (u^T y).  The projection is scaled by 1-alpha. Only alpha=1 removes it.
    Changing the sign of u does nothing. This is not additive steering.  Positive and negative are labels for
    the contrast, not a promise about the sign of the outcome."""
    if not isinstance(positive_ids, list) or not positive_ids or len(positive_ids) > 64:
        raise ValueError("positive_ids must be a non-empty list of up to 64 activation ids")
    if not isinstance(negative_ids, list) or not negative_ids or len(negative_ids) > 64:
        raise ValueError("negative_ids must be a non-empty list of up to 64 activation ids")
    positive = [load("activations", item) for item in positive_ids]
    negative = [load("activations", item) for item in negative_ids]
    width = positive[0]["width"]
    if any(item["width"] != width for item in positive + negative):
        raise ValueError("all activations must have the same width")
    chosen = tensor or positive[0]["tensor"]
    if any(item["tensor"] != chosen for item in positive + negative):
        raise ValueError("all activations must come from the same tensor")
    if any(item.get("model") != positive[0].get("model") for item in positive + negative):
        raise ValueError("all activations must come from the same model")

    def mean(group):
        return [sum(item["mean"][index] for item in group) / len(group) for index in range(width)]

    positive_mean, negative_mean = mean(positive), mean(negative)
    difference = [a - b for a, b in zip(positive_mean, negative_mean)]
    norm = math.sqrt(sum(value * value for value in difference))
    if norm < 1e-8:
        raise ValueError("the two activation groups have the same mean; nothing to steer")
    direction = [[index, difference[index] / norm] for index in range(width) if difference[index] != 0.0]
    text = hypothesis or (f"CAA direction: mean({positive[0]['label']}, n={len(positive)}) - "
                          f"mean({negative[0]['label']}, n={len(negative)}); alpha={float(alpha)}")
    if len(text) > 2000:
        raise ValueError("hypothesis is longer than 2000 characters")
    adapter = write_adapter(chosen, float(alpha), direction, text, allow_any_layer=allow_any_layer)
    return {"adapter_id": adapter["adapter_id"], "tensor": chosen, "alpha": float(alpha),
            "positive": positive[0]["label"], "negative": negative[0]["label"],
            "positive_n": len(positive), "negative_n": len(negative), "difference_norm": round(norm, 6),
            **({"warnings": adapter["warnings"]} if adapter.get("warnings") else {}),
            "note": "negative alpha amplifies the (positive - negative) direction; positive alpha removes it"}


BENCH_ROOT = ROOT / "bench"
try:
    import psutil
except ImportError:
    psutil = None


def _norm_answer(text):
    text = re.sub(r"\s+", " ", str(text)).strip().casefold()
    # '<' and '>' belong in the strip set: the model sometimes wraps a list answer in angle
    # brackets ('<no, yes, no>' for target 'no, yes, no'), and without them BBEH web_of_lies-1
    # graded a correct run as a failure — the grader was wrong, not the model (EVALUATION.md).
    return text.strip(" .,!?:;\"'`*_()[]{}<>")


def _answer_line(text):
    """Last line with the model's wrapper removed ('Final answer: X', '**X**').

    Without this a correct run scores as a failure because the model answers
    'Final answer: 2' while the target is '2' — the grader, not the model, was wrong.
    """
    lines = [line for line in str(text or "").strip().splitlines() if line.strip()]
    line = lines[-1].strip() if lines else ""
    line = re.sub(r"(?i)^\W*final\s*answer\s*[:：]\s*", "", line)
    line = re.sub(r"(?i)^\W*answer\s*[:：]\s*", "", line)
    return line.strip().strip("*_`").strip()


def _bench_chat(prompt, adapter_id, max_tokens, timeout=240, _retries=0, effort=None,
                sampling=None, reasoning_budget=None):
    headers = {"Content-Type": "application/json", "X-Strata-SelfEdit-Trial": "1",
               "X-Strata-Adapter": adapter_id or "off"}
    body = {"model": TRIAL_MODEL, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": int(max_tokens), "temperature": 0.0}
    if effort:
        # The engine's own template decides the preamble from this value;
        # 'xhigh' is the max-thinking setting of qwen4-35b-a3b-q4km.
        body["reasoning_effort"] = str(effort)
    # Optional parity with trials_runner: a caller may pin sampling and the reasoning budget explicitly.
    if isinstance(sampling, dict):
        body.update({k: v for k, v in sampling.items()})
    if reasoning_budget:
        body["reasoning_budget_tokens"] = int(reasoning_budget)
    started = time.time()
    request = Request(TRIAL_SERVER.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(),
                      headers, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            applied = response.headers.get("X-Strata-Adapter")
            payload = json.loads(response.read())
    except HTTPError as exc:
        detail = exc.read()[:200]
        # The lease is exclusive: a second concurrent request gets 409 lease_conflict and the
        # loser's whole leg is voided (or silently measured with someone else's adapter). Backing
        # off and retrying is the only correct behaviour; 409 is not a property of the adapter.
        if exc.code == 409 and _retries < 4:
            time.sleep(3.0 + 2.0 * _retries)
            return _bench_chat(prompt, adapter_id, max_tokens, timeout=timeout, _retries=_retries + 1,
                               effort=effort)
        return {"error": f"HTTP {exc.code}: {detail!r}", "elapsed_s": round(time.time() - started, 1)}
    except URLError as exc:
        # The lease endpoint swaps blue/green and briefly drops the listener; a transport
        # error is not a property of the adapter, so retry instead of voiding the case.
        if _retries < 4:
            time.sleep(4.0)
            return _bench_chat(prompt, adapter_id, max_tokens, timeout=timeout, _retries=_retries + 1,
                               effort=effort)
        return {"error": str(exc), "elapsed_s": round(time.time() - started, 1)}
    if applied != (adapter_id or "off"):
        return {"error": f"Unverified bench identity: {applied}", "applied": applied}
    choice = (payload.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    return {"content": message.get("content") or "", "finish": choice.get("finish_reason"),
            "usage": payload.get("usage") or {}, "applied": applied,
            "elapsed_s": round(time.time() - started, 1)}


def _free_gb():
    if psutil is None:
        return None
    try:
        return round(psutil.virtual_memory().available / (1024 ** 3), 2)
    except Exception:
        return None


def _screen_prompt(case):
    return "Answer the following problem. Show your work, then put only the final answer on the last line, with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:"


def _bench_key(case, effort=None):
    from trials_runner import build_identity
    identity = build_identity(TRIAL_SERVER, TRIAL_MODEL)
    if not identity.get("status_ok") or not identity.get("trial_runtime"):
        raise ValueError("Cannot reuse a benchmark without an identified live runtime")
    blob_dict = dict(contract="screen-v3", identity=identity, case=case, effort=effort,
                     prompt=_screen_prompt(case), temperature=0.0, parent="off")
    blob = json.dumps(blob_dict, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()


def _quick_eval_run(adapter_id, suite="bbeh-hard", max_cases=6, max_seconds=240, early_stop_losses=2,
                    effort=None):
    """Fresh exploratory parent and candidate, no promotion or historical baseline."""
    artifact = load("adapters", adapter_id)
    path = BENCH_ROOT / (str(suite) + ".json")
    if not path.is_file():
        raise ValueError(f"unknown suite {suite!r}; put a JSON file in {BENCH_ROOT}")
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data.get("cases") or []
    if not cases:
        raise ValueError("the suite has no cases")
    cache_root = BENCH_ROOT / "cache"
    cache_dir = cache_root if not effort else cache_root / f"effort-{effort}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    wins = losses = ties = both_failed = unknown = 0
    started = time.time()
    stop_reason = "max_cases"
    for case in cases[:max(1, min(int(max_cases), len(cases)))]:
        if time.time() - started > float(max_seconds):
            stop_reason = "time_budget"
            break
        free = _free_gb()
        # The screening measures over HTTP against the resident engine, so the client itself needs
        # almost no RAM; a fixed 4 GB floor silently screened nothing on a 47 GB box where the
        # engine holds 32 GB.  Override with STRATA_QUICK_EVAL_MIN_RAM_GB (0 disables the guard).
        floor = float(os.environ.get("STRATA_QUICK_EVAL_MIN_RAM_GB", "4.0"))
        if free is not None and free < floor:
            stop_reason = f"low_RAM_{free}GB"
            break
        prompt = _screen_prompt(case)
        base = _bench_chat(prompt, artifact.get("parent"), case.get("max_tokens", 1100), effort=effort)
        candidate = _bench_chat(prompt, adapter_id, case.get("max_tokens", 1100), effort=effort)
        base_ok = (not base.get("error")) and _norm_answer(_answer_line(base.get("content"))) == _norm_answer(case["target"])
        cand_ok = (not candidate.get("error")) and _norm_answer(_answer_line(candidate.get("content"))) == _norm_answer(case["target"])
        if (base.get("error") or candidate.get("error") or
                base.get("finish") != "stop" or candidate.get("finish") != "stop"):
            # Censored observations are not evidence of reasoning changes.
            verdict = "unknown"
            unknown += 1
        elif cand_ok and not base_ok:
            verdict = "win"; wins += 1
        elif base_ok and not cand_ok:
            verdict = "loss"; losses += 1
        elif base_ok and cand_ok:
            verdict = "tie"; ties += 1
        else:
            verdict = "both_failed"; both_failed += 1
        rows.append({"case": case["id"], "verdict": verdict, "base_passed": bool(base_ok),
                     "base_finish": base.get("finish"), "candidate_finish": candidate.get("finish"),
                     "base_applied": base.get("applied"), "fresh": True,
                     "candidate_passed": bool(cand_ok), "base_error": base.get("error"),
                     "candidate_error": candidate.get("error"),
                     "base_tokens": (base.get("usage") or {}).get("completion_tokens"),
                     "candidate_tokens": (candidate.get("usage") or {}).get("completion_tokens"),
                     "applied": candidate.get("applied"),
                     "base_tail": (base.get("content") or "").strip()[-120:],
                     "candidate_tail": (candidate.get("content") or "").strip()[-120:]})
        if losses >= int(early_stop_losses):
            stop_reason = "early_stop_losses"
            break
    verdict = ("promising" if wins >= 2 and losses == 0 and not unknown else
               "reject" if losses >= int(early_stop_losses) else "inconclusive")
    return {"suite": suite, "adapter_id": adapter_id, "alpha": artifact.get("alpha"),
            "rows": rows, "summary": {"wins": wins, "losses": losses, "ties": ties,
            "both_failed": both_failed, "unknown": unknown, "cases_run": len(rows),
            "stop_reason": stop_reason, "elapsed_s": round(time.time() - started, 1),
            "free_RAM_GB": _free_gb(), "verdict": verdict}}


def quick_eval(adapter_id, suite="bbeh-hard", max_cases=6, max_seconds=240, early_stop_losses=2,
               effort=None, wait_seconds=15):
    """Screening as a background job: the MCP client gives up at 60 s, the measurement does not.

    Returns the finished summary when it lands inside wait_seconds, otherwise a job_id to poll
    with job_status. Same measurement as before — only the transport changed.
    """
    load("adapters", adapter_id)
    if not (BENCH_ROOT / (str(suite) + ".json")).is_file():
        raise ValueError(f"unknown suite {suite!r}; put a JSON file in {BENCH_ROOT}")
    options = {"adapter_id": adapter_id, "suite": suite, "max_cases": max_cases,
               "max_seconds": max_seconds, "early_stop_losses": early_stop_losses, "effort": effort}
    return start_job("quick_eval", _quick_eval_run, options, wait_seconds=wait_seconds,
                     note="poll job_status(job_id); the screening keeps running after the call returns")


def baseline_trial(manifest_ref=None, trial_bundle=None, run_id=None, wait_seconds=0, parent_id=None):
    """Measure the parent only on a bundle and fill the per-case base cache."""
    return submit_trial(adapter_id=None, trial_bundle=trial_bundle, manifest_ref=manifest_ref,
                        run_id=run_id, wait_seconds=wait_seconds, parent_id=parent_id)


def plan_trial(adapter_id, editor_adapter_id=None):
    candidate = load("adapters", adapter_id)
    if editor_adapter_id is not None:
        load("adapters", editor_adapter_id)
    trial = {"adapter_id": adapter_id, "target_parent": candidate["parent"],
             "editor_adapter_id": editor_adapter_id, "status": "ready",
             "runtime": f"serve lease at {TRIAL_SERVER}; use submit_trial with a bundle",
             "execution": "base and candidate serially on one engine, identical inputs and budget"}
    return {"trial_id": record("trials", trial), **trial}


def check_trial_environment(environment, grader_command=None):
    """Probe the exact local image and its declared tools without inference."""
    from trial_environment import preflight
    preflight(environment, grader_command)
    return {"ok": True, "image": environment["image"], "tools": environment.get("required_tools", [])}


def validate_bundle(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("trial_bundle must be an object")
    budget = bundle.get("budget") or {}
    if budget and (not isinstance(budget, dict) or
                   not isinstance(budget.get("max_total_tokens", 0), int) or
                   budget.get("max_total_tokens", 0) < 0):
        raise ValueError("budget.max_total_tokens must be a non-negative integer")
    max_tokens = bundle.get("max_tokens", 64)
    if type(max_tokens) is not int or not 1 <= max_tokens <= MAX_TEST_OUTPUT_TOKENS:
        raise ValueError(f"max_tokens must be an integer in [1, {MAX_TEST_OUTPUT_TOKENS}]")
    promotion = bundle.get("promotion", "capability")
    if promotion not in ("capability", "diagnostic"):
        raise ValueError("promotion must be 'capability' or 'diagnostic'")
    cost_gain = bundle.get("cost_gain_tokens", 0)
    if not isinstance(cost_gain, int) or isinstance(cost_gain, bool) or cost_gain < 0:
        raise ValueError("cost_gain_tokens must be a non-negative integer")
    groups = bundle.get("groups")
    if not isinstance(groups, list) or not groups:
        raise ValueError("groups must be a non-empty list")
    seen = set()
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("id"), str) or not group["id"]:
            raise ValueError("every group needs a string id")
        if group["id"] in seen:
            raise ValueError("group ids must be unique")
        seen.add(group["id"])
        defaults = group.get("defaults") or {}
        if not isinstance(defaults, dict):
            raise ValueError(f"group {group['id']}: defaults must be an object")
        cases = group.get("cases") or []
        ref = group.get("cases_ref")
        if not cases and not ref:
            raise ValueError(f"group {group['id']}: no cases and no cases_ref")
        if ref is not None:
            if not isinstance(ref, str) or not ref.startswith("artifact:"):
                raise ValueError(f"group {group['id']}: cases_ref must be artifact:<path>")
            path = Path(ref[len("artifact:"):])
            if not path.is_absolute():
                path = ROOT / path
            path = path.resolve()
            if ROOT.resolve() not in path.parents:
                raise ValueError(f"group {group['id']}: cases_ref must stay under SelfEditMCP")
            if not path.is_file():
                raise ValueError(f"group {group['id']}: cases_ref file is missing")
        for index, case in enumerate(cases):
            if not isinstance(case, dict):
                raise ValueError(f"group {group['id']}: case {index} must be an object")
            driver = case.get("driver") or defaults.get("driver")
            graders = case.get("graders") or defaults.get("graders")
            if not isinstance(driver, dict) or driver.get("id") not in DRIVERS:
                raise ValueError(f"group {group['id']}: case {index} needs a supported driver")
            if not isinstance(graders, list) or not graders:
                raise ValueError(f"group {group['id']}: case {index} needs graders")
            for grader in graders:
                if not isinstance(grader, dict) or grader.get("id") not in GRADERS:
                    raise ValueError(f"group {group['id']}: case {index} has an unsupported grader")
            inp = case.get("input")
            if not isinstance(inp, dict):
                raise ValueError(f"group {group['id']}: case {index} needs input")
            if driver["id"] == "prompt" and not isinstance(inp.get("prompt"), str):
                raise ValueError(f"group {group['id']}: case {index} needs input.prompt")
            if driver["id"] == "chat" and not isinstance(inp.get("messages"), list):
                raise ValueError(f"group {group['id']}: case {index} needs input.messages")
            if driver["id"] in {"workspace", "pi_workspace"} and not isinstance(inp.get("task"), str):
                raise ValueError(f"group {group['id']}: case {index} needs input.task")
            if driver["id"] in {"workspace", "pi_workspace"} and not isinstance(inp.get("files", {}), dict):
                raise ValueError(f"group {group['id']}: case {index} needs input.files as an object")
            if "environment" in inp:
                if driver["id"] != "pi_workspace":
                    raise ValueError("input.environment requires the pi_workspace driver")
                from trial_environment import validate_spec
                validate_spec(inp["environment"])
            if driver["id"] == "pi_workspace":
                if not all(isinstance(value, str) for value in inp.get("files", {}).values()):
                    raise ValueError(f"group {group['id']}: case {index} needs text input.files")
                for field in ("step_tokens", "max_steps"):
                    if field in inp and (type(inp[field]) is not int or inp[field] < 1):
                        raise ValueError(f"group {group['id']}: case {index} needs positive input.{field}")
    return bundle


def start_runner(trial_id):
    work = ROOT / "trials" / trial_id
    work.mkdir(parents=True, exist_ok=True)
    python = PORTABLE / "Strata/runtime/bin/python/python.exe"
    exe = str(python) if python.is_file() else sys.executable
    flags = 0x00000008 | 0x00000200 if os.name == "nt" else 0   # DETACHED | NEW PROCESS GROUP
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    with (work / "runner.log").open("ab") as log:
        subprocess.Popen([exe, "-u", str(ROOT / "trials_runner.py"), trial_id], cwd=str(ROOT),
                         stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                         env=env, creationflags=flags)


def submit_trial(adapter_id=None, trial_bundle=None, manifest_ref=None, run_id=None, wait_seconds=0,
                 baseline_id=None, parent_id=None):
    """Run a candidate against a bundle, or with adapter_id=None measure the parent only.

    A baseline submission runs just the base leg and fills the per-case base cache; a later
    candidate trial with the same case keys reuses those observations (EVALUATION.md).
    """
    baseline_only = adapter_id is None
    adapter = None if baseline_only else load("adapters", adapter_id)
    if parent_id is not None:
        load("adapters", parent_id)
        if adapter is not None and adapter.get("parent") != parent_id:
            raise ValueError("parent_id differs from the candidate artifact's declared parent")
    target_parent = adapter.get("parent") if adapter else parent_id
    if baseline_id is not None:
        base_sub = load("trials", baseline_id)
        if base_sub.get("kind") != "baseline_submission":
            raise ValueError("baseline_id must reference a baseline submission")
        if base_sub.get("model") != TRIAL_MODEL:
            raise ValueError("the baseline was measured with a different model")
        if base_sub.get("target_parent") != target_parent:
            raise ValueError("the baseline was measured with a different parent")
        if trial_bundle is None and manifest_ref is None:
            trial_bundle = base_sub["bundle"]
    if (trial_bundle is None) == (manifest_ref is None):
        raise ValueError("Give exactly one of trial_bundle or manifest_ref.")
    if manifest_ref is not None:
        path = Path(str(manifest_ref))
        path = path.resolve() if path.is_absolute() else (ROOT / path).resolve()
        if ROOT.resolve() not in path.parents:
            raise ValueError("manifest_ref must stay under SelfEditMCP.")
        if not path.is_file():
            raise ValueError("manifest_ref does not exist.")
        trial_bundle = json.loads(path.read_text(encoding="utf-8"))
    if not baseline_only and trial_bundle.get("promotion", "capability") == "capability":
        registry_path = ROOT / "trials" / "regressions" / "core.json"
        if registry_path.is_file():
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
            present = {str(case.get("id")) for group in (trial_bundle.get("groups") or [])
                       for case in (group.get("cases") or [])}
            extra = [case for case in (registry.get("cases") or []) if case.get("id") not in present]
            if extra:
                # A capability claim is checked against the registered regression set: a package
                # that only tests its own narrow prompts must still keep the previously shown skills.
                trial_bundle = dict(trial_bundle)
                trial_bundle["groups"] = list(trial_bundle.get("groups") or []) + [
                    {"id": "regressions", "driver": {"id": "prompt", "version": "1"}, "cases": extra}]
    bundle = validate_bundle(trial_bundle)
    if (not baseline_only and bundle.get("promotion", "capability") == "capability"
            and adapter.get("scope") == "diagnostic"):
        raise ValueError("the adapter's own hypothesis declares diagnostic-only; "
                         "submit it with promotion='diagnostic' or author a capability claim")
    if not baseline_only and bundle.get("promotion", "capability") == "capability":
        if not any(case.get("held_out") for group in bundle.get("groups") or []
                   for case in (group.get("cases") or [])):
            raise ValueError("a capability bundle needs at least one held_out case: "
                             "a promotion must repeat on a case the editor did not pick the adapter on")
    # Snapshot every referenced case file: the submission is immutable and the trial
    # must replay exactly the bytes it was accepted with, not whatever the path holds later.
    case_files = {}
    for group in bundle.get("groups") or []:
        ref = group.get("cases_ref")
        if not ref:
            continue
        path = Path(str(ref)[len("artifact:"):])
        path = path.resolve() if path.is_absolute() else (ROOT / path).resolve()
        raw = path.read_text(encoding="utf-8")
        case_files[str(ref)] = {"path": str(path), "sha256": hashlib.sha256(raw.encode()).hexdigest(),
                                 "content": raw}
    fingerprint = hashlib.sha256(encode({"bundle": bundle, "case_files": {
        ref: item["sha256"] for ref, item in case_files.items()}}).encode()).hexdigest()
    submission = {"kind": "baseline_submission" if baseline_only else "trial_submission",
                  "protocol": TRIAL_PROTOCOL, "adapter_id": adapter_id,
                  "target_parent": target_parent,
                  "hypothesis": adapter.get("hypothesis") if adapter else
                  "Baseline: the parent model measured on this package.",
                  "baseline_id": baseline_id, "bundle": bundle,
                  "case_files": case_files, "bundle_sha256": fingerprint,
                  "server": TRIAL_SERVER, "model": TRIAL_MODEL,
                  "run_id": run_id}
    import research_gate
    research_gate.validate_design(list(research_gate.records(submission)))
    trial_id = record("trials", submission)
    state_path = ROOT / "trials" / trial_id / "state.json"
    state_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with state_path.open("x", encoding="utf-8") as state_file:
            json.dump({"trial_id": trial_id, "status": "queued", "stage": "queued", "cases": []}, state_file)
    except FileExistsError:
        try:
            status = json.loads(state_path.read_text(encoding="utf-8")).get("status", "unknown")
        except (OSError, ValueError):
            status = "queued"
    else:
        status = "queued"
        try:
            start_runner(trial_id)
        except OSError as exc:
            from trials_runner import write_json
            write_json(state_path, {"trial_id": trial_id, "status": "failed", "stage": "start",
                                    "cases": [], "error": str(exc)})
            raise
    if wait_seconds:
        deadline = time.time() + min(float(wait_seconds), 180.0)
        while time.time() < deadline:
            try:
                state = json.loads(state_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                state = {}
            if state.get("status") in ("passed", "failed", "baseline", "invalid", "cancelled"):
                return {"kind": "strata.selfedit.submission", **trial_result(trial_id)}
            time.sleep(1.0)
        return {"kind": "strata.selfedit.submission", "trial_id": trial_id, "status": "running", "timed_out": True,
                "hint": "the runner continues; poll trial_result"}
    return {"kind": "strata.selfedit.submission", "trial_id": trial_id, "status": status, "adapter_id": adapter_id,
            "baseline": baseline_only, "baseline_id": baseline_id,
            "target_parent": submission["target_parent"], "bundle_sha256": fingerprint,
            "bundle_sha256_short": fingerprint[:24],
            "case_files": {ref: item["sha256"] for ref, item in case_files.items()},
            "submission": str(ROOT / "trials" / (trial_id + ".json"))}


def set_editor_adapter(adapter_id=None):
    """The editor pins this chat to an adapter (null: the base model).

    The tool validates the artifact against the running server and reports that the switch
    is accepted for the NEXT request.  The actual per-chat binding is carried by the Pi
    extension (X-Strata-Adapter on the next provider request); Strata confirms the applied
    hash on that request (response header X-Strata-Adapter) and in /v1/adapter-leases.
    """
    binding = {"kind": "strata.selfedit.editor_binding", "accepted": True,
               "adapter_id": adapter_id, "applies": "next_request",
               "server_url": TRIAL_SERVER.rstrip("/"), "model_id": TRIAL_MODEL}
    if adapter_id is None:
        return binding
    leader_path = ROOT / "leader.json"
    leader = json.loads(leader_path.read_text(encoding="utf-8")) if leader_path.is_file() else {}
    if leader.get("adapter_id") != adapter_id:
        raise ValueError("Only the accepted leader can be bound to the editor. Test candidates with submit_trial.")
    artifact = load("adapters", adapter_id)
    from trials_runner import build_identity
    runtime = build_identity(TRIAL_SERVER, TRIAL_MODEL).get("trial_runtime")
    if not runtime or leader.get("trial_runtime") != runtime or artifact.get("model") != MODEL.name:
        raise ValueError("Leader needs approval on this model and runtime")
    info = {"adapter_id": adapter_id, "supported": None}
    try:
        with urlopen(f"{TRIAL_SERVER}/v1/editor/adapters/{adapter_id}", timeout=3) as response:
            info = json.loads(response.read())
    except HTTPError as exc:
        raise ValueError(f"Strata refused the adapter: HTTP {exc.code} {exc.read()[:300]!r}")
    except URLError as exc:
        raise ValueError(f"Strata could not validate the editor binding: {exc.reason}") from exc
    if info.get("supported") is not True:
        raise ValueError(f"adapter targets layer {info.get('layer')}, the running engine captured another layer")
    return {**binding, "trial_runtime": runtime, "format": artifact["format"], "alpha": artifact.get("alpha"),
            "tensor": artifact.get("tensor"), "server": info}


def trial_result(trial_id, cursor=0):
    submission = load("trials", trial_id)
    work = ROOT / "trials" / trial_id
    state_path = work / "state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    else:
        state = {"status": "queued", "stage": "queued", "cases": []}
    cases = state.get("cases") or []
    cursor = max(0, int(cursor))
    page = cases[cursor:cursor + 50]
    result = {"trial_id": trial_id, "status": state.get("status"), "stage": state.get("stage"),
              "adapter_id": submission["adapter_id"], "target_parent": submission.get("target_parent"),
              "hypothesis": submission.get("hypothesis"), "summary": state.get("summary"),
              "cases": page, "next_cursor": cursor + len(page) if cursor + len(page) < len(cases) else None,
              "decision_trial_id": state.get("decision_trial_id"), "leader": state.get("leader"),
              "publication_missing": state.get("publication_missing"),
              "error": state.get("error")}
    detailed = work / "result.json"
    if detailed.exists():
        result["detailed_result"] = str(detailed)
        if cursor==0:
            try:
                result["next_checks"]=iteration.review(trial_id)["next_checks"]
            except (KeyError,ValueError,OSError) as exc:
                result["review_error"]=str(exc)
    return result


def cancel_trial(trial_id):
    current = trial_result(trial_id)
    if current["status"] in {"queued", "running"}:
        (ROOT / "trials" / trial_id / "cancel.requested").touch()
        return {"trial_id": trial_id, "status": current["status"], "cancel_requested": True,
                "note": "The in-flight leg finishes and releases its lease before the trial stops."}
    return {"trial_id": trial_id, "status": current["status"], "cancel_requested": False}


def journal_experiment(entry):
    """Keep immutable editor observations linked to their actual trial and adapter."""
    if not isinstance(entry, dict):
        raise ValueError("entry must be an object")
    for key in ("question", "mechanism", "finding", "next_question"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError(f"{key} must be a non-empty string")
    trial = trial_result(entry.get("trial_id"))
    if trial["status"] not in {"passed", "failed", "invalid", "baseline", "cancelled"}:
        raise ValueError("Record a finding after the linked trial finishes.")
    if entry.get("supersedes"):
        load("trials/experience", entry["supersedes"])
    folder = ROOT / "trials" / "experience"
    folder.mkdir(exist_ok=True)
    entry = dict(entry, parent=trial["target_parent"], adapter=trial["adapter_id"],
                 trial_status=trial["status"], verdict=(trial["summary"] or {}).get("status"))
    key = record("trials/experience", entry)
    return {"entry_id": key, "artifact": f"trials/experience/{key}.json"}


def find_experiments(query="", parent=None, cursor=0, limit=12):
    cursor, limit = max(0, int(cursor)), max(1, min(30, int(limit)))
    folder = ROOT / "trials" / "experience"
    entries = []
    for path in sorted(folder.glob("*.json"), key=lambda item: (item.stat().st_mtime_ns, item.name), reverse=True):
        entry = json.loads(path.read_text(encoding="utf-8"))
        if parent is not None and (entry.get("parent") or "off") != parent:
            continue
        if query.casefold() not in " ".join(str(entry.get(key, "")) for key in
                                           ("question", "mechanism", "finding", "failure_class")).casefold():
            continue
        entries.append({"entry_id": path.stem, **entry})
    page = entries[cursor:cursor + limit]
    return {"items": page, "next_cursor": cursor + len(page) if cursor + len(page) < len(entries) else None}


def list_trial_manifests(query="", cursor=0, limit=20):
    """Find actual manifests with a compact preview, without guessing filenames."""
    cursor, limit = max(0, int(cursor)), max(1, min(50, int(limit)))
    folder = ROOT / "trials" / "manifests"
    matches = sorted((p for p in folder.glob("*.json") if query.casefold() in p.stem.casefold()),
                     key=lambda p: p.name.casefold())
    items = []
    for path in matches[cursor:cursor + limit]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            groups = data.get("groups") or []
            items.append({"manifest_ref": path.relative_to(ROOT).as_posix(), "promotion": data.get("promotion"),
                          "groups": [{"id": group.get("id"), "inline_cases": len(group.get("cases") or []),
                                      "cases_ref": group.get("cases_ref")} for group in groups]})
        except (ValueError, OSError, AttributeError) as exc:
            items.append({"manifest_ref": path.relative_to(ROOT).as_posix(), "error": str(exc)})
    return {"items": items, "next_cursor": cursor + len(items) if cursor + len(items) < len(matches) else None}


def _saved_leg(trial_id, case_id, leg):
    submission = load("trials", trial_id)
    if leg not in ("base", "candidate"):
        raise ValueError("leg must be base or candidate")
    path = leg_artifact(ROOT / "trials" / trial_id, case_id, leg)
    if not path.is_file():
        raise ValueError("Unknown completed leg. Inspect trial_result for the exact case id.")
    return submission, json.loads(path.read_text(encoding="utf-8")), path


def trajectory_checkpoints(trial_id, case_id, leg="base", cursor=0, limit=12):
    from trajectory_tools import describe
    _, data, path = _saved_leg(trial_id, case_id, leg)
    return {"artifact": path.relative_to(ROOT).as_posix(),
            **describe(data, max(0, int(cursor)), max(1, min(25, int(limit))))}


def fork_workspace_trial(trial_id, case_id, checkpoint, event, branches, max_tokens,
                         reasoning_effort, leg="base", max_steps=1, adapter_id=None):
    from trajectory_tools import make_bundle
    submission, data, path = _saved_leg(trial_id, case_id, leg)
    source_adapter = submission.get("adapter_id" if leg == "candidate" else "target_parent")
    source = {"trial_id": trial_id, "case": case_id, "leg": leg, "adapter": source_adapter,
              "artifact": path.relative_to(ROOT).as_posix(),
              "sha256": hashlib.sha256(encode(data).encode()).hexdigest()}
    bundle = make_bundle(data, source, checkpoint, event, branches, max_tokens, reasoning_effort, max_steps)
    return submit_trial(adapter_id=adapter_id, trial_bundle=bundle, parent_id=source_adapter)


def schema(properties, required=()):
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


STRING = {"type": "string"}
OPTIONAL_ID = {"type": ["string", "null"]}
def _ct():
    import cycle_tools
    return cycle_tools


def reference_align(**kw):
    return _ct().reference_align(**{k: v for k, v in kw.items() if v is not None})


def prefix_test(**kw):
    if "adapter_id" in kw:
        kw["adapter"] = kw.pop("adapter_id")
    return _ct().prefix_test(**{k: v for k, v in kw.items() if v is not None})


def bench_measure(**kw):
    if "adapter_id" in kw:
        kw["adapter"] = kw.pop("adapter_id")
    return _ct().bench_measure(**{k: v for k, v in kw.items() if v is not None})


def flip_table(**kw):
    return _ct().flip_table(**{k: v for k, v in kw.items() if v is not None})


from layer_scan import scan as scan_layers
import iteration
checkpoint_ref=schema({"trial_id":STRING,"case_id":STRING,"checkpoint":{"type":"integer","minimum":0}},
                      ("trial_id","case_id","checkpoint"))
TOOLS = {
    "review_trial": (iteration.review,
        "Audit saved answers without inference. Find grader mismatches, tool failures, checkpoints and next checks.",
        schema({"trial_id":STRING,"cursor":{"type":"integer"},"limit":{"type":"integer"}},("trial_id",))),
    "prepare_local_replay": (iteration.prepare_local_replay,
        "Build two short continuations from a failed workspace checkpoint and a distinct passing control. "
        "Use real parent trial_id, case_id, checkpoint for each. Returns manifest_ref. Run baseline_trial then submit_trial.",
        schema({"target":checkpoint_ref,"control":checkpoint_ref,"max_tokens":{"type":"integer"},
                "max_steps":{"type":"integer"}},("target","control"))),
    "scan_layers": (scan_layers,
        "Hot bare prefill capture across all live QSA/GDN outputs by default. Matched sham and rollback. "
        "adapter_id is setup metadata only. Use circuit_diagnostic for causal donor swaps.",
        schema({"adapter_id": STRING, "tokens":{"type":"array","items":{"type":"integer"}},
                "position":{"type":"integer"}, "layers":{"type":"array","items":{"type":"integer"}},
                "margin_tokens":{"type":"array","items":{"type":"integer"}}},("adapter_id","tokens","position"))),
    "diagnostic_points": (diagnostic_points,
        "List model points, tensor shapes, available captures/interventions and live rank by layer.",
        schema({"layer": {"type": "integer"}, "cursor": {"type": "integer"}, "limit": {"type": "integer"}})),
    "measure_weight_slice": (measure_weight_slice,
        "Read and measure a bounded slice of trunk or PLE weights. For 3D expert tensors select an expert. "
        "Returns exact float32 artifact and scale statistics.",
        schema({"tensor": STRING, "row_start": {"type": "integer"}, "row_count": {"type": "integer"},
                "column_start": {"type": "integer"}, "column_count": {"type": "integer"},
                "expert": {"type": "integer"}, "source": {"enum": ["trunk", "ple"]}},
               ("tensor", "row_start", "row_count", "column_start", "column_count"))),
    "pack_factored_adapter": (pack_factored_adapter,
        "Freeze compiled QSA/GDN factors as an adapter ID for paired trials and editor binding. "
        "Entries contain proposal and optional scale; use parent to preserve earlier components "
        "and drop_tensors for deliberate ablations.",
        schema({"entries": {"type": "array", "items": schema({"proposal": STRING, "scale": {"type": "number"}}, ("proposal",))},
                "hypothesis": STRING, "parent": OPTIONAL_ID, "drop_tensors": {"type": "array", "items": STRING},
                "drop_legacy": {"type": "boolean"}},
               ("entries", "hypothesis"))),
    "build_projection_program": (build_projection_program,
        "Compile reproducible QSA and GDN factors without gradient descent. For fit, provide rows "
        "with input snapshot and terms [{snapshot,scale}], optional protected snapshots, rank, ridge and protection. "
        "For compose, provide terms [{proposal,scale}]. Both support max_frobenius.",
        schema({"tensor": STRING, "program": {"type": "object"},
                "input_format": {"type": "string", "enum": ["fp16", "bf16", "f32"]}},
               ("tensor", "program", "input_format"))),
    "journal_experiment": (journal_experiment,
        "Save an immutable finding with trial_id, question, mechanism, finding, next_question "
        "and optional failure_class, evidence references, or supersedes entry ID.",
        schema({"entry": {"type": "object"}}, ("entry",))),
    "find_experiments": (find_experiments,
        "Search prior findings by mechanism, failure class or text and optionally a parent adapter ('off' for bare).",
        schema({"query": STRING, "parent": STRING, "cursor": {"type": "integer"}, "limit": {"type": "integer"}})),
    "list_trial_manifests": (list_trial_manifests,
        "Find actual trial manifest paths by name. Use the returned manifest_ref with submit_trial.",
        schema({"query": STRING, "cursor": {"type": "integer"}, "limit": {"type": "integer"}})),
    "trajectory_checkpoints": (trajectory_checkpoints,
        "Inspect workspace actions and archived checkpoints from a completed trial leg. "
        "Enable input.capture_checkpoints on a workspace case to make it forkable.",
        schema({"trial_id": STRING, "case_id": STRING, "leg": STRING,
                "cursor": {"type": "integer"}, "limit": {"type": "integer"}}, ("trial_id", "case_id"))),
    "fork_workspace_trial": (fork_workspace_trial,
        "Queue short observed, intervention and control branches from one workspace checkpoint. "
        "Each branch has id, role, graders and optional observation or replacement files. "
        "Use workspace_action with step and expected to check a structured action. "
        "Choose max_tokens and reasoning_effort. The source adapter is the parent.",
        schema({"trial_id": STRING, "case_id": STRING, "checkpoint": {"type": "integer"}, "event": STRING,
                "branches": {"type": "array", "items": {"type": "object"}}, "max_tokens": {"type": "integer"},
                "reasoning_effort": STRING, "leg": STRING, "max_steps": {"type": "integer"},
                "adapter_id": {"type": ["string", "null"]}},
               ("trial_id", "case_id", "checkpoint", "event", "branches", "max_tokens", "reasoning_effort"))),
    "reference_align": (reference_align,
        "Locate the last confirmed prefix and the first false state claim in a stored trace, using an "
        "independent simulator over the case text (shuffled_objects). Returns expected state and the "
        "next dependent operation.",
        schema({"suite": STRING, "case_id": STRING, "effort": STRING, "window": {"type": "integer"}},
               ())),
    "prefix_test": (prefix_test,
        "Causal same-prefix test: continue a trajectory from the pre-error prefix under a stated state "
        "(correct | drift | none) at equal budget and score the exact pair set against the simulator.",
        schema({"suite": STRING, "case_id": STRING, "k": {"type": "integer"},
                "n": {"type": "integer"}, "state": {"type": "string", "enum": ["correct", "drift", "none"]},
                "state_override": STRING, "adapter_id": STRING, "effort": STRING,
                "max_tokens": {"type": "integer"}}, ())),
    "bench_measure": (bench_measure,
        "One resumable bench leg on the trial server: base (no adapter) or a candidate, at a fixed "
        "reasoning effort, writing the standard trials/harness JSON.",
        schema({"suite": STRING, "cases": {"type": "array", "items": STRING}, "adapter_id": STRING,
                "effort": {"type": "string", "enum": ["xhigh", "high", "low", "off"]}, "tag": STRING,
                "max_seconds": {"type": "integer"}}, ())),
    "flip_table": (flip_table,
        "Gained / lost / kept between two result files, optionally restricted to held-out case ids.",
        schema({"a_path": STRING, "b_path": STRING, "held": {"type": "array", "items": STRING}},
               ("a_path", "b_path"))),
    "projection_diagnostic": (start_projection_diagnostic,
        "Measure one native prefill projection and optionally patch it with a captured donor. "
        "Runs base/patch/base on the already resident experimental Strata.",
        schema({"adapter_id": STRING, "tokens": {"type": "array", "items": {"type": "integer"}},
                "layer": {"type": "integer"}, "position": {"type": "integer"},
                "operation": {"type": "string", "enum": ["qsa_output", "ssm_output"]}, "donor": STRING,
                "margin_tokens": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2}},
               ("adapter_id", "tokens", "layer", "position"))),
    "circuit_diagnostic": (start_circuit_diagnostic,
        "Submit multi-site prefill capture/intervention arms across QSA, GDN and MoE on the already resident experimental Strata. "
        "Read docs/PROJECTION_DIAGNOSTICS.md for plan fields and causal controls.",
        schema({"adapter_id": STRING, "tokens": {"type": "array", "items": {"type": "integer"}},
                "plan": {"type": "object"}, "prefill_chunk": {"type": "integer"},
                "max_new": {"type": "integer", "minimum": 1, "maximum": 8192},
                "margin_tokens": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2}},
               ("adapter_id", "tokens", "plan"))),
    "factored_projection_trial": (start_factored_trial,
        "Run baseline, full factored QSA edit and rollback on the already resident experimental Strata. "
        "Accepts a proposal from fit_projection_adapter and checks first logits.",
        schema({"adapter_id": STRING, "tokens": {"type": "array", "items": {"type": "integer"}},
                "proposal": STRING, "layer": {"type": "integer"},
                "margin_tokens": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2}},
               ("adapter_id", "tokens", "proposal", "layer"))),
    "analyze_projection_weights": (analyze_projection_weights,
        "Measure weight transfer on recorded input/output rows and report reconstruction error and singular "
        "gains; the resident trunk's own block quant is decoded (Q4_K, Q5_K, Q6_K, …), and the answer names it.",
        schema({"tensor": STRING, "snapshots": {"type": "array", "items": STRING},
                "input_format": {"type": "string", "enum": ["fp16", "bf16", "f32"]}},
               ("tensor", "snapshots", "input_format"))),
    "fit_projection_adapter": (fit_projection_adapter,
        "Fit rank-r input/output directions from measured snapshots and protected rows (rank > 1 is the larger adapter). "
        "For a runnable adapter use build_projection_program with tensor, then pack_factored_adapter.",
        schema({"pairs": {"type": "array", "items": schema({"source": STRING, "donor": STRING}, ("source", "donor"))},
                "protected": {"type": "array", "items": STRING},
                "input_format": {"type": "string", "enum": ["fp16", "bf16", "f32"]},
                "ridge": {"type": "number"}, "protection": {"type": "number"},
                "rank": {"type": "integer"}},
               ("pairs", "protected", "input_format"))),
    "contrast_proposal": (contrast_proposal,
        "Hand causal contrast: left = normalize(y_correct - y_failing), right = normalize(x_correct - x_failing), "
        "gain-corrected sign; magnitude by target_shift (fraction of the source output norm). No optimization.",
        schema({"source": STRING, "donor": STRING,
                "input_format": {"type": "string", "enum": ["fp16", "bf16", "f32"]},
                "magnitude": {"type": "number"}, "target_shift": {"type": "number"}},
               ("source", "donor", "input_format"))),
    "mean_contrast": (mean_contrast,
        "CAA-style mean hand contrast over several failing->correct pairs (a statistic, no least squares). "
        "One direction, one magnitude, ready for apply_factored_live.",
        schema({"pairs": {"type": "array", "items": schema({"source": STRING, "donor": STRING}, ("source", "donor"))},
                "input_format": {"type": "string", "enum": ["fp16", "bf16", "f32"]},
                "target_shift": {"type": "number"}}, ("pairs", "input_format"))),
    "apply_factored_live": (apply_factored_live,
        "Apply a fitted rank-r proposal to the already resident Strata immediately (hot, no restart) or switch it off. "
        "The factor persists for subsequent chat requests.",
        schema({"proposal": STRING, "layer": {"type": "integer"}, "enable": {"type": "boolean"},
                "server": STRING}, ("proposal", "layer"))),
    "apply_factored_multi": (apply_factored_multi,
        "Apply several per-layer rank-r factors simultaneously on the resident engine (hot). "
        "Each entry is {layer, proposal}; 2-8 entries.",
        schema({"entries": {"type": "array",
                            "items": schema({"layer": {"type": "integer"}, "proposal": STRING}, ("layer", "proposal"))},
                "enable": {"type": "boolean"},
                "server": STRING}, ("entries",))),
    "capture_decode": (capture_decode,
        "Capture the QSA input/output at a generated token position (decode-time) on the resident engine. "
        "The files feed fit_projection_adapter with input_format='f32'.",
        schema({"adapter_id": STRING, "tokens": {"type": "array", "items": {"type": "integer"}},
                "layer": {"type": "integer"}, "position": {"type": "integer"}, "max_new": {"type": "integer"}},
               ("adapter_id", "tokens", "layer", "position"))),
    "answer_margin": (answer_margin,
        "Fast measurement: next-token logits after a reasoning prefix, returned as the margin between answer "
        "letters. One prefill instead of a full generation; use it to screen edits before a full run. "
        "Pass tokens directly or as tokens_file (comma-separated IDs).",
        schema({"tokens": {"type": "array", "items": {"type": "integer"}},
                "tokens_file": STRING,
                "letters": {"type": "array", "items": {"type": "string"}}}, ())),
    "score_sequence_logprobs": (score_sequence_logprobs,
        "Teacher-forced log-prob of a whole sequence after a prefix, not one letter's margin. Scores multi-token "
        "answers (matrices, write_file vs repeat, </think> vs another loop turn) and returns target minus "
        "alternative so an edit can be screened on the same footing.",
        schema({"prefix_tokens": {"type": "array", "items": {"type": "integer"}},
                "target_tokens": {"type": "array", "items": {"type": "integer"}},
                "alt_tokens": {"type": "array", "items": {"type": "integer"}},
                "tokens_file": STRING,
                "adapter_id": STRING}, ())),
    "compile_wsp_adapter": (compile_wsp_adapter,
        "Closed-form operator assembly without gradients: whitened fit with protected null space (thought_patch), "
        "Fisher/LDA detector plus p99 threshold (gated_neuron), norm-preserving columns (spherical_columns). "
        "Gate/norm fields are emitted for factored_kernel_v2; only thought_patch is runnable on today's kernel.",
        schema({"mode": {"type": "string"},
                "pairs": {"type": "array", "items": {"type": "object"}},
                "protected": {"type": "array", "items": {"type": "string"}},
                "tensor": STRING, "rank": {"type": "integer"}, "target_shift": {"type": "number"},
                "input_format": {"type": "string"}}, ("pairs", "input_format"))),
    "causal_site_scan": (causal_site_scan,
        "Rank layer/direction candidates by measured first-logit change on the resident engine via probe-paired "
        "arms; rows whose rollback leg is not bitwise equal to baseline are reported but not read as effects.",
        schema({"tokens": {"type": "array", "items": {"type": "integer"}},
                "candidates": {"type": "array", "items": {"type": "object"}},
                "margin_tokens": {"type": "array", "items": {"type": "integer"}},
                "adapter_id": STRING, "max_new": {"type": "integer"}}, ("tokens", "candidates"))),
    "paired_contrast_stats": (paired_contrast_stats,
        "Signal quality of contrast rows before building an adapter: rho, kappa = n*rho^2/d and a split-half "
        "cosine. Refuse to fit when the rows cannot support a direction in this width.",
        schema({"pairs": {"type": "array", "items": {"type": "object"}},
                "input_format": {"type": "string"}, "half": {"type": "integer"}}, ("pairs", "input_format"))),
    "preflight_falsify": (preflight_falsify,
        "Offline filter before spending an ABBA trial: leave-one-out residual on held-out pairs versus an "
        "equal-effort random direction and shuffled targets. A candidate that beats neither null is noise.",
        schema({"pairs": {"type": "array", "items": {"type": "object"}},
                "protected": {"type": "array", "items": {"type": "string"}},
                "input_format": {"type": "string"}, "rank": {"type": "integer"}}, ("pairs", "protected", "input_format"))),
    "route_select": (route_select,
        "Score a test prompt against library entries: for each entry capture the test state at the entry's "
        "(layer, position) and compare its input direction (cosine, gain, leave-one-out z). Returns the ranking. "
        "Pass tokens/entries directly or as tokens_file and entries_file.",
        schema({"tokens": {"type": "array", "items": {"type": "integer"}},
                "entries": {"type": "array", "items": {"type": "object"}},
                "tokens_file": STRING, "entries_file": STRING,
                "adapter_id": STRING}, ())),
    "list_tensors": (tensors, "List up to 80 matching trunk or PLE tensors, optionally including expert tensors.",
                     schema({"prefix": STRING, "source": {"enum": ["trunk", "ple"]},
                             "include_experts": {"type": "boolean"}}, ("prefix",))),
    "write_adapter": (write_adapter, "Write a hand-authored rank-one output projection. Direction is normalized. "
                      "Any editable layer is allowed: allow_any_layer=true builds an adapter for a layer the "
                      "resident engine did not capture (usable once prepare_engine starts that layer).",
                      schema({"tensor": STRING, "alpha": {"type": "number"},
                              "direction": {"type": "array", "items": {"type": "array", "minItems": 2, "maxItems": 2,
                                                                     "items": {"type": "number"}}},
                              "hypothesis": STRING, "parent": OPTIONAL_ID,
                              "allow_any_layer": {"type": "boolean"}},
                             ("tensor", "alpha", "direction", "hypothesis"))),
    "analytic_probe": (analytic_probe, "Compute displacement on supplied projection outputs without running the model. "
                       "Pass one flat vector of the adapter's width or several of them.",
                       schema({"adapter_id": STRING, "outputs": {"type": "array", "items": {
                           "anyOf": [{"type": "number"},
                                     {"type": "array", "items": {"type": "number"}}]}}},
                           ("adapter_id", "outputs"))),
    "plan_trial": (plan_trial, "Record a paired trial specification and its runtime readiness.",
                   schema({"adapter_id": STRING, "editor_adapter_id": OPTIONAL_ID}, ("adapter_id",))),
    "check_trial_environment": (
        check_trial_environment,
        "Check the pinned local image, declared executables and workspace mount without inferencing. "
        "Pass the intended oracle.command as grader_command when the check uses its own runner.",
        schema({"environment": {"type": "object"}, "grader_command": {"type": ["string", "null"]}},
               ("environment",))),
    "submit_trial": (submit_trial,
                     f"Read {EVALUATION_GUIDE} before designing or submitting trials. "
                     "Run a paired evaluation. Native Pi drivers are pi_prompt with input.prompt and "
                     "pi_workspace with input.task and private input.files. Optional input.environment pins a local "
                     "container image by SHA-256 and enables offline shell commands. Use workspace_tests with "
                     "oracle.command or oracle.tests_code. Set max_tokens up to 60000 "
                     "and choose reasoning_effort, reasoning_budget_tokens and sampling per bundle or case. "
                     "sampling supports temperature, top_p, top_k, min_p, repetition_penalty, "
                     "presence_penalty, frequency_penalty, penalty_last_n and seed. "
                     "Trials default to greedy without penalties. Omit adapter_id "
                     "to measure the parent only (baseline run); pass baseline_id on a candidate "
                     "trial to reuse its base observations when the case keys match.",
                     schema({"adapter_id": {"type": ["string", "null"]},
                             "parent_id": {"type": ["string", "null"]},
                             "baseline_id": {"type": ["string", "null"]},
                             "trial_bundle": {"type": ["object", "null"]},
                             "manifest_ref": {"type": ["string", "null"]},
                             "run_id": {"type": ["string", "null"]},
                             "wait_seconds": {"type": "integer", "minimum": 0, "maximum": 180}})),
    "trial_result": (trial_result,
                     "Read a trial's status, summary and page of per-case results (cursor only reads).",
                     schema({"trial_id": STRING, "cursor": {"type": "integer"}}, ("trial_id",))),
    "cancel_trial": (cancel_trial, "Cancel a queued trial or stop a running trial between legs.",
                     schema({"trial_id": STRING}, ("trial_id",))),
    "list_editable_tensors": (list_editable_tensors,
                              "List the GGUF matrices the SelfEdit engine can hook (from the catalog).",
                              schema({})),
    "probe_activations": (probe_activations,
                          "CAA-style collection: run prompts and store the mean pre-edit output of the editable "
                          "layer as activation artifacts. Feed their ids to make_direction. Needs the lease "
                          "server running with STRATA_SELFEDIT_PROBE_MEAN=1.",
                          schema({"prompts": {"type": "array", "items": {"type": "string"}},
                                  "label": STRING,
                                  "adapter_id": {"type": ["string", "null"]},
                                  "tensor": {"type": ["string", "null"],
                                             "description": "editable tensor; default = the layer the lease engine captures"},
                                  "max_tokens": {"type": "integer", "minimum": 1, "maximum": 64}},
                                 ("prompts", "label"))),
    "make_direction": (make_direction,
                       "Compute u = normalize(mean(positive) - mean(negative)) from activation ids and write "
                       "a projector y-alpha*u*(u^T y). Sign of u is irrelevant. alpha=1 removes, 2 reflects. Use factored edits for conditional shifts. Read RECURSION.md.",
                       schema({"positive_ids": {"type": "array", "items": {"type": "string"}},
                               "negative_ids": {"type": "array", "items": {"type": "string"}},
                               "alpha": {"type": "number"},
                               "hypothesis": {"type": ["string", "null"]},
                               "tensor": {"type": ["string", "null"]},
                               "allow_any_layer": {"type": "boolean"}},
                              ("positive_ids", "negative_ids"))),
    "quick_eval": (quick_eval,
                   "Fast screening on a hard benchmark subset (default bbeh-hard): the parent is cached per "
                   "case, the candidate runs only the subset, and the run stops early on losses, time or low "
                   "RAM. Runs as a background job — the call returns a job_id to poll with job_status, or the "
                   "finished summary when it lands inside wait_seconds. A 'promising' verdict means submit the "
                   "full trial; it is not a promotion.",
                   schema({"adapter_id": STRING,
                           "suite": {"type": "string"},
                           "max_cases": {"type": "integer", "minimum": 1, "maximum": 32},
                           "max_seconds": {"type": "integer", "minimum": 30, "maximum": 1800},
                           "early_stop_losses": {"type": "integer", "minimum": 1, "maximum": 8},
                           "wait_seconds": {"type": "integer", "minimum": 0, "maximum": 50,
                                            "description": "wait this long for a finished summary; 0 = return the job at once"},
                           "effort": {"type": "string", "enum": ["xhigh", "high", "low", "off"],
                                      "description": "engine reasoning budget; xhigh = max thinking"}},
                          ("adapter_id",))),
    "job_status": (job_status,
                   "Progress and result of a background job started by quick_eval or prefix_test "
                   "(status running/done/error, elapsed_s, result).",
                   schema({"job_id": STRING}, ("job_id",))),
    "run_status": (run_status,
                   "Outcome of a projection/circuit diagnostic run by its run_id: result.json inline plus the "
                   "log tail. Use it instead of trying to open the paths the launcher returns.",
                   schema({"run_id": STRING}, ("run_id",))),
    "read_artifact": (read_artifact,
                      "Read one file inside SelfEditMCP — result JSON, run logs, proposals, token files. Binary "
                      "snapshots are reported, not dumped.",
                      schema({"path": STRING,
                              "max_chars": {"type": "integer", "minimum": 200, "maximum": 200000},
                              "offset": {"type": "integer", "minimum": 0},
                              "tail": {"type": "boolean", "description": "return the end of the file (logs)"}},
                             ("path",))),
    "engine_info": (engine_info,
                    "What the resident engine captures and accepts right now: model, max context, engine_layer, "
                    "width, lease support, every editable layer, factored slot count.",
                    schema({})),
    "prepare_engine": (prepare_engine,
                       "Write a lease-server config (plus startup file and PowerShell launcher) for ANY editable "
                       "layer, with optional factored slots and optional prompt cache. Nothing is started: one "
                       "model fits the GPU, so stop the resident server first. Use it to make an adapter for "
                       "another layer actually runnable.",
                       schema({"layer": {"type": "integer"},
                               "port": {"type": "integer", "minimum": 1024, "maximum": 65535},
                               "factored_layers": {"oneOf": [{"type": "array", "items": {"type": "integer"}},
                                                            {"const": "all"}]},
                               "factored_rank": {"type": "integer", "minimum": 1, "maximum": 64},
                               "prompt_cache": {"type": "boolean"},
                               "max_context": {"type": "integer", "minimum": 4096, "maximum": 1048576}},
                              ("layer",))),
    "baseline_trial": (baseline_trial,
                       "Measure the parent model only on a trial bundle (no adapter) and fill the per-case base "
                       "cache; later candidate trials with the same case keys reuse those observations.",
                       schema({"trial_bundle": {"type": ["object", "null"]},
                               "manifest_ref": {"type": ["string", "null"]},
                               "parent_id": {"type": ["string", "null"]},
                               "run_id": {"type": ["string", "null"]},
                               "wait_seconds": {"type": "integer", "minimum": 0, "maximum": 180}})),
    "set_editor_adapter": (set_editor_adapter,
                           "Pin this chat's next request to an adapter (null returns to the base model). "
                           "Strata confirms the applied hash on that request.",
                           schema({"adapter_id": {"type": ["string", "null"]}})),
}


def run(cmd, args=None):
    """Dispatch one strata-selfedit sub-tool by name with a JSON argument object.

    The codemode bridge: the model calls this single tool with a command string instead of
    naming every sub-tool, which keeps its trained direct-call pattern from firing."""
    if not isinstance(cmd, str) or cmd not in TOOLS or cmd == "run":
        raise ValueError(f"Unknown sub-tool: {cmd!r}")
    if args is None:
        args = {}
    if not isinstance(args, dict):
        raise ValueError("args must be a JSON object.")
    return TOOLS[cmd][0](**args)


# Keep only the bound trial path for candidates in Pi.
for unsafe_name in ("apply_factored_live","apply_factored_multi","factored_projection_trial"):
    TOOLS.pop(unsafe_name,None)

TOOLS["run"] = (run,
                "Dispatch one strata-selfedit sub-tool by name with a JSON argument object. Commands: "
                "review_trial, prepare_local_replay, scan_layers, route_select, answer_margin, capture_decode, "
                "fit_projection_adapter, build_projection_program, pack_factored_adapter, contrast_proposal, mean_contrast, list_editable_tensors, "
                "probe_activations, quick_eval, job_status, run_status, read_artifact, engine_info, "
                "list_trial_manifests, trajectory_checkpoints, fork_workspace_trial, journal_experiment, find_experiments, "
                "prepare_engine, submit_trial, trial_result, cancel_trial, baseline_trial, projection_diagnostic, "
                "circuit_diagnostic, list_tensors, diagnostic_points, measure_weight_slice, write_adapter, set_editor_adapter.",
                schema({"cmd": STRING, "args": {"type": "object"}}, ("cmd",)))


def dispatch(request):
    method = request.get("method")
    params = request.get("params", {})
    if method == "initialize":
        requested = params.get("protocolVersion")
        supported = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
        return {"protocolVersion": requested if requested in supported else supported[-1],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "strata-self-edit", "version": "0.1.0"},
                "instructions": f"Read {EVALUATION_GUIDE} before designing or submitting evaluations. "
                                "SelfEdit creates Qwen adapters and runs paired trial bundles."}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": name, "description": desc, "inputSchema": inputs}
                          for name, (_, desc, inputs) in TOOLS.items()]}
    if method == "tools/call":
        try:
            fn = TOOLS[params["name"]][0]
            value = fn(**params.get("arguments", {}))
            return {"content": [{"type": "text", "text": encode(value)}]}
        except (KeyError, TypeError, ValueError, OSError, OverflowError) as exc:
            return {"isError": True, "content": [{"type": "text", "text": str(exc)}]}
        except Exception as exc:                 # noqa: BLE001 - a tool error must never kill the server
            return {"isError": True,
                    "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}]}
    raise KeyError(method)


def main():
    for line in sys.stdin.buffer:
        request_id = None
        try:
            if len(line) > MAX_REQUEST:
                raise ValueError("Request exceeds 256 KiB.")
            request = json.loads(line)
            if not isinstance(request, dict):
                raise ValueError("Expected one JSON-RPC object.")
            if "id" not in request:
                continue
            request_id = request["id"]
            reply = {"result": dispatch(request)}
        except KeyError:
            reply = {"error": {"code": -32601, "message": "Method not found"}}
        except (TypeError, ValueError, AttributeError) as exc:
            reply = {"error": {"code": -32600, "message": str(exc)}}
        except Exception as exc:                     # noqa: BLE001 - never lose the request loop
            reply = {"error": {"code": -32603, "message": f"{type(exc).__name__}: {exc}"}}
        print(encode({"jsonrpc": "2.0", "id": request_id, **reply}), flush=True)


if __name__ == "__main__":
    main()

