"""Paired SelfEdit probe in ONE Strata process.

The engine is started once with --serve --prompt-cache 0 (every request resets the
session with session_zero), SelfEdit is configured with a device strength descriptor,
and the same prompt is submitted several times with `selfedit=<alpha|off>`:

    base -> base -> base -> alpha=0 -> alpha=ne0 -> base

Per request the engine writes the first verify-window logits (dump_first_logits=) and
the projection-output probe ring (proj_dump=).  The script compares the logits
bitwise/with max-abs deltas and summarises the projection dots.
"""
import argparse
import ctypes
import hashlib
import json
from array import array
import math
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parent
PORTABLE = ROOT.parent
ENGINE = ROOT / "strata-test-build" / "strata.exe"


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [
        (name, ctypes.c_uint64) for name in (
            "total_physical", "available_physical", "total_pagefile", "available_pagefile",
            "total_virtual", "available_virtual", "available_extended_virtual",
        )
    ]


def available_gib():
    memory = MemoryStatus()
    memory.length = ctypes.sizeof(memory)
    fn = ctypes.windll.kernel32.GlobalMemoryStatusEx
    fn.argtypes = [ctypes.POINTER(MemoryStatus)]
    fn.restype = ctypes.c_int
    if not fn(ctypes.byref(memory)):
        return None
    return memory.available_physical / (1 << 30)


class Engine:
    def __init__(self, command, env, log_path):
        self.log = log_path.open("wb")
        self.trace = (log_path.parent / "stdout.log").open("w", encoding="utf-8")
        self.proc = subprocess.Popen(command, env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=self.log)
        self.lines = queue.Queue()
        self.stderr_reader = threading.Thread(target=self._read_stderr, daemon=True)
        self.stdout_reader = threading.Thread(target=self._read_stdout, daemon=True)
        self.stdout_reader.start()
        self.stderr_reader.start()
        self.lowest_gib = available_gib()

    def _read_stdout(self):
        for raw in iter(self.proc.stdout.readline, b""):
            text = raw.decode("utf-8", "replace").rstrip("\r\n")
            self.trace.write(text + "\n")
            self.trace.flush()
            self.lines.put(text)
        self.lines.put(None)

    def _read_stderr(self):
        stream = self.proc.stderr
        if stream is None:
            return
        try:
            for _ in iter(stream.readline, b""):
                pass
        except Exception:
            pass

    def send(self, line):
        self.proc.stdin.write((line + "\n").encode("utf-8"))
        self.proc.stdin.flush()

    def wait_line(self, predicate, timeout, settle=None):
        deadline = time.monotonic() + timeout
        collected = []
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=0.5)
            except queue.Empty:
                free = available_gib()
                if free is not None:
                    self.lowest_gib = min(self.lowest_gib, free)
                continue
            if line is None:
                raise RuntimeError("engine closed stdout")
            collected.append(line)
            if predicate(line):
                if settle is not None:
                    settle(line, collected)
                return line, collected
            if self.proc.poll() is not None and self.lines.empty():
                raise RuntimeError(f"engine exited with code {self.proc.returncode} before answering")
        raise TimeoutError("engine did not answer in %.0f s" % timeout)

    def close(self, timeout=60):
        try:
            self.send("QUIT")
        except Exception:
            pass
        try:
            self.proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.log.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapter_id")
    parser.add_argument("--capture-parent")
    parser.add_argument("prompt_tokens", type=Path)
    parser.add_argument("--cases", default="base,base,base,zero,edit,base",
                        help="comma-separated case names: base, zero or edit")
    parser.add_argument("--max-new", type=int, default=8)
    parser.add_argument("--suffix-draft", type=int, default=0,
                        help="0 = no prompt-lookup drafting (deterministic control); 3 = stock profile")
    parser.add_argument("--cpu-share", default="0",
                        help="0/off = the stock prompt CPU share off; auto/1 = stock measured share; "
                             "a fraction (e.g. 0.65) = that fixed share")
    parser.add_argument("--state-hash", action="store_true",
                        help="enable STRATA_STATE_HASH (a full session fingerprint per request)")
    parser.add_argument("--spec", type=int, default=6)
    parser.add_argument("--expert-cache", type=int, default=128)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--engine", type=Path, default=ENGINE)
    parser.add_argument("--hot-server", type=str,
                        help="base URL of the resident engine, e.g. http://127.0.0.1:8083")
    parser.add_argument("--prefill-chunk", type=int, default=1024)
    parser.add_argument("--circuit-plan", type=Path)
    parser.add_argument("--factored-proposal", type=Path)
    parser.add_argument("--factored-layer", type=int)
    parser.add_argument("--projection-layer", type=int)
    parser.add_argument("--projection-position", type=int)
    parser.add_argument("--projection-operation", choices=("qsa_output", "ssm_output"), default="qsa_output")
    parser.add_argument("--margin-tokens", nargs=2, type=int, metavar=("PREFERRED", "ALTERNATIVE"))
    parser.add_argument("--projection-donor", type=Path,
                        help="Previously captured .before.f32, or use the first base request as an exact control.")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-f0-9]{24}", args.adapter_id):
        parser.error("Expected a candidate ID from write_adapter.")
    raw = (ROOT / "adapters" / (args.adapter_id + ".json")).read_text(encoding="utf-8").rstrip("\n")
    if hashlib.sha256(raw.encode()).hexdigest()[:24] != args.adapter_id:
        parser.error("Adapter hash mismatch.")
    adapter = json.loads(raw)
    # A factored adapter carries its tensors per component and has no top-level
    # tensor / output_dim / unit_direction / alpha.  The offline hook still needs a
    # valid rank-1 config to satisfy STRATA_SELFEDIT_FILE, but the real factors arrive
    # through --factored-proposal, so here the rank-1 config is a no-op placeholder.
    if args.hot_server and (args.circuit_plan or args.projection_position is not None):
        # The hot capture endpoint never reads this offline configuration.
        match = ("", "0")
        direction = []
        edit_alpha = 0.0
    elif adapter.get("format") == "strata.output-projection.factored.v1":
        components = adapter.get("components") or []
        if not components:
            parser.error("Factored adapter has no components.")
        first = components[0]
        match = re.fullmatch(r"blk\.(\d+)\.attn_output\.weight", first.get("tensor", ""))
        if not match:
            parser.error("Factored component tensor is not a QSA output projection.")
        direction = [0.0] * int(first.get("output_dim") or 0)
        edit_alpha = 0.0
    else:
        match = re.fullmatch(r"blk\.(\d+)\.attn_output\.weight", adapter["tensor"])
        if not match or adapter["parent"] is not None or not adapter["alpha"]:
            parser.error("This offline hook accepts one nonzero QSA output adapter with no parent.")
        direction = [0.0] * adapter["output_dim"]
        for index, value in adapter["unit_direction"]:
            direction[index] = value
        edit_alpha = adapter["alpha"]
    ids = [int(v) for v in re.split(r"[\s,]+", args.prompt_tokens.read_text(encoding="utf-8").strip()) if v]
    if not ids:
        parser.error("Empty prompt token file.")
    single = args.projection_position is not None
    diagnostic = single or args.circuit_plan is not None
    factored = args.factored_proposal is not None
    if factored and (diagnostic or args.factored_layer is None or args.factored_layer < 0):
        parser.error("Choose a factored layer and use the factored control separately from patching.")
    if args.circuit_plan and (single or args.projection_donor):
        parser.error("Use a circuit plan or a single projection, separately.")
    if args.prefill_chunk <= 0:
        parser.error("The prefill chunk size must be positive.")
    if single != (args.projection_layer is not None):
        parser.error("Pass projection layer and position together.")
    if single and not (0 <= args.projection_position < len(ids) + args.max_new):
        parser.error("The projection position must be within prefill or the requested completion.")
    if args.projection_donor and not single:
        parser.error("A donor requires a projection layer and position.")
    if (diagnostic or factored) and not args.hot_server:
        import shutil
        gpu = shutil.which("nvidia-smi")
        if not gpu:
            parser.error("Cannot verify exclusive diagnostic access to the V100.")
        usage = subprocess.check_output(
            [gpu, "--query-gpu=memory.used", "--format=csv,noheader,nounits"], text=True).splitlines()
        free = available_gib()
        if len(usage) != 1 or int(usage[0]) > 128 or free is None or free < 30:
            parser.error("The direct diagnostic requires a free single GPU and 30 GiB available system RAM.")
    if not args.hot_server and not args.engine.is_file():
        parser.error("The experimental Strata executable is missing.")

    directory = args.out or (ROOT / "trials" / ("paired-" + uuid.uuid4().hex))
    directory.mkdir(parents=True)
    directory = directory.resolve()
    if (diagnostic or factored) and any(char.isspace() for char in str(directory)):
        parser.error("The current stdio protocol requires an output directory without whitespace.")
    donor = None
    if args.projection_donor:
        donor = directory / "donor.f32"
        donor.write_bytes(args.projection_donor.read_bytes())
    config = directory / "selfedit.cfg"
    # alpha 0 at start: every request names its own state.
    config.write_text(f"{match[1]} {len(direction)} 0\n" + " ".join(map(str, direction)) + "\n", encoding="ascii")

    case_values = {
        "base": "off",
        "zero": "0",
        "edit": repr(float(edit_alpha)),
    }
    cases = [name.strip() for name in args.cases.split(",") if name.strip()]
    if single:
        case_values["patch"] = "off"
        cases = ["base", "patch", "base"]
    if args.circuit_plan:
        from circuit_trials import stage

        def resolve(reference):
            path = (ROOT / reference).resolve(strict=True)
            if not path.is_relative_to(ROOT.resolve()) or not path.is_file():
                raise ValueError("Circuit artifacts must be files under SelfEditMCP.")
            return path

        plan = json.loads(args.circuit_plan.read_text(encoding="utf-8"))
        targets, arms, contrasts = stage(plan, directory, len(ids), resolve)
        cases = list(arms)
        case_values.update(dict.fromkeys(cases, "off"))
    for name in cases:
        if name not in case_values:
            parser.error(f"Unknown case {name!r}.")

    env = dict(os.environ, STRATA_L3_PF="1", STRATA_SELFEDIT_ALLOW_SERVE="1",
               STRATA_SELFEDIT_FILE=str(config))
    env.pop("STRATA_DUMP_FIRST_LOGITS", None)
    env.pop("STRATA_FACTORED_ADAPTER_FILE", None)
    if factored:
        from circuit_trials import stage_factors
        rank, left, right = stage_factors(args.factored_proposal, directory, "factored")
        descriptor = directory / "factored.cfg"
        descriptor.write_text(f"{args.factored_layer} {rank} {left} {right}\n", encoding="utf-8")
        env["STRATA_FACTORED_ADAPTER_FILE"] = str(descriptor)
        cases = ["base", "factored", "rollback"]
        case_values.update(dict.fromkeys(cases, "off"))
    if diagnostic:
        env["STRATA_PROJECTION_DIAGNOSTIC"] = "1"
    if args.state_hash:
        env["STRATA_STATE_HASH"] = "1"
    if args.cpu_share in ("0", "off"):
        env["STRATA_PREFILL_CPU_SHARE"] = "0"
    elif args.cpu_share not in ("auto", "1"):
        env["STRATA_PREFILL_CPU_SHARE"] = args.cpu_share
    model = PORTABLE / "models/qwen4"
    profile = PORTABLE / "Strata/data/qwen4/expert-profile.bin"
    command = [str(args.engine.resolve()), "--gpu", "0", "--pack", str(model / "pack"),
               "--native", str(model / "Qwen4-35B-A3B-trunk40.gguf"),
               "--ple-gguf", str(model / "Qwen4-35B-A3B-ple.gguf"), "--ple-io", "direct",
               "--kv", "int8", "--max-context", "8192", "--prefill", str(args.prefill_chunk),
               "--spec", str(args.spec), "--spec-min-p", "0.7", "--pcie-frac", "0.35",
               "--expert-cache", str(args.expert_cache), "--adapt-every", "0",
               "--expert-profile", str(profile), "--suffix-draft", str(args.suffix_draft),
               "--lookup-max-t", "0", "--serve", "--prompt-cache", "0"]

    log_dir = PORTABLE / "logs/selfedit/probe" / ("projection-" + uuid.uuid4().hex) if (diagnostic or factored) else directory
    log_dir.mkdir(parents=True, exist_ok=True)
    engine_log = log_dir / "engine.log"
    engine = None if args.hot_server else Engine(command, env, engine_log)
    results = {"adapter_id": args.adapter_id, "engine_sha256": (None if args.hot_server else hashlib.sha256(args.engine.read_bytes()).hexdigest()),
               "prompt_sha256": hashlib.sha256(args.prompt_tokens.read_bytes()).hexdigest(),
               "prompt_tokens": len(ids), "max_new": args.max_new, "spec": args.spec,
               "suffix_draft": args.suffix_draft, "cpu_share": args.cpu_share,
               "margin_tokens": args.margin_tokens,
               "cases": [], "engine": args.hot_server or str(args.engine),
               "engine_log": str(engine_log) if engine else None}
    outputs = {}
    tokens_out = {}
    factor_needs_rollback = False
    try:
        if engine:
            engine.wait_line(lambda line: line.startswith("READY"), 600)
        elif directory.name != "output" or not re.fullmatch(r"[a-f0-9]{32}", directory.parent.name):
            raise ValueError("Hot diagnostics require the MCP-created job workspace.")
        for index, name in enumerate(cases):
            prefix = directory / f"{index:02d}-{name}"
            value = case_values[name]
            request = (f"GEN {args.max_new} selfedit={value} seed=1 "
                       f"dump_first_logits={prefix}.logits proj_dump={prefix}.proj "
                       + ",".join(map(str, ids)))
            if diagnostic:
                if single and index == 0 and donor is None:
                    donor = Path(str(prefix) + ".before.f32")
                manifest = prefix.with_suffix(".manifest")
                if args.circuit_plan:
                    from circuit_trials import write_manifest
                    write_manifest(manifest, directory, targets, arms[name], name)
                else:
                    donor_path = donor.as_posix() if name == "patch" else "-"
                    manifest.write_text(
                        f"{args.projection_operation} {args.projection_layer} {args.projection_position} "
                        f"{prefix.as_posix()} {donor_path}\n", encoding="utf-8")
                before_tokens, token_text = request.rsplit(" ", 1)
                request = f"{before_tokens} projection_diagnostic={manifest.as_posix()} {token_text}"
            if factored:
                before_tokens, token_text = request.rsplit(" ", 1)
                flag = "on" if name == "factored" else "off"
                request = f"{before_tokens} factored={flag} {token_text}"
            produced = []
            if args.hot_server:
                from urllib.request import Request, urlopen
                mode = "capture" if diagnostic else "factored" if name == "factored" else "base"
                # Diagnostic scratch resets for each capture. All arms must see the
                # exact same token sequence and the same absolute positions.
                arm_ids = ids
                data = json.dumps({"job_id": directory.parent.name, "arm": prefix.name,
                                   "mode": mode, "tokens": arm_ids, "max_new": args.max_new,
                                   "capture_parent": args.capture_parent, "scoped": mode == "factored"}).encode()
                http_request = Request(args.hot_server + "/v1/selfedit/diagnostic", data=data,
                                       headers={"Content-Type": "application/json"}, method="POST")
                from urllib.error import HTTPError
                # The resident engine serves the editor as well, so a diagnostic arm is turned
                # away with 409 while a chat generation holds the FIFO. 120 s was not enough for
                # a ten-arm sweep to get through; make the wait tunable and default it higher.
                wait_seconds = float(os.environ.get("STRATA_HOT_DIAGNOSTIC_WAIT", "900"))
                deadline = time.monotonic() + wait_seconds
                while True:
                    try:
                        if mode == "factored":
                            factor_needs_rollback = True
                        with urlopen(http_request, timeout=300) as response:
                            receipt = json.loads(response.read())
                        break
                    except HTTPError as exc:
                        detail = exc.read(2048).decode(errors="replace")
                        if exc.code != 409 or time.monotonic() >= deadline:
                            raise RuntimeError(f"Hot diagnostic HTTP {exc.code}: {detail}") from exc
                        time.sleep(2)
                if args.capture_parent:
                    if receipt.get("capture_identity") != args.capture_parent or not receipt.get("capture_runtime"):
                        raise RuntimeError("Missing native parent proof. Update running Strata before collecting edited activations.")
                    results.setdefault("capture_proofs", []).append([receipt["capture_identity"],receipt["capture_runtime"]])
                pid = receipt.get("engine_pid")
                if not pid or results.setdefault("engine_pid", pid) != pid:
                    raise RuntimeError("The engine restarted or did not attest its process identity.")
                produced = receipt["tokens"]
                if mode == "base":
                    factor_needs_rollback = False
            else:
                engine.send(request)
    
                def settle(line, collected, produced=produced):
                    for item in collected:
                        if item.startswith("T "):
                            produced.append(int(item.split()[1]))
    
                done_line, _ = engine.wait_line(lambda line: line.startswith("DONE") or line.startswith("ERR"),
                                                240, settle)
                if done_line.startswith("ERR"):
                    raise RuntimeError(f"request {name}: {done_line}")
            logits_path = Path(str(prefix) + ".logits")
            if not logits_path.is_file() or logits_path.stat().st_size % 4:
                raise RuntimeError(f"request {name}: no valid first logits at {logits_path}")
            payload = logits_path.read_bytes()
            vector = array("f")
            vector.frombytes(payload)
            if not all(map(math.isfinite, vector)):
                raise RuntimeError(f"request {name}: non-finite logits")
            outputs[name + f"#{index}"] = vector
            tokens_out[name + f"#{index}"] = produced
            ring_path = Path(str(prefix) + ".proj.ring.json")
            ring = json.loads(ring_path.read_text()) if ring_path.is_file() else {"executions": 0, "entries": []}
            state = None
            if args.state_hash:
                for line in reversed(engine_log.read_text(errors="replace").splitlines()):
                    if "STATE_HASH L=" in line:
                        state = line.split("STATE_HASH ", 1)[1]
                        break
            entry = {"case": name, "index": index, "selfedit": value,
                     "logits_sha256": hashlib.sha256(payload).hexdigest(),
                     "vocabulary": len(vector), "tokens": produced,
                     "state_hash": state,
                     "probe_executions": ring.get("executions", 0),
                     "probe_entries": ring.get("entries", [])}
            if args.margin_tokens:
                from projection_analysis import logit_margin
                entry["logit_margin"] = logit_margin(vector, *args.margin_tokens)
            results["cases"].append(entry)
    finally:
        if engine:
            engine.close()
        if args.hot_server and factor_needs_rollback:
            from urllib.request import Request, urlopen
            data = json.dumps({"job_id": directory.parent.name, "arm": "cleanup-rollback",
                               "mode": "base", "tokens": ids[:2], "max_new": 1}).encode()
            try:
                request = Request(args.hot_server + "/v1/selfedit/diagnostic", data=data,
                                  headers={"Content-Type": "application/json"}, method="POST")
                with urlopen(request, timeout=10) as response:
                    response.read()
            except OSError as exc:
                print(f"Emergency factor rollback could not be verified: {exc}", file=sys.stderr)

    keys = list(outputs)
    base_key = keys[0]
    comparisons = []
    for key in keys[1:]:
        a, b = outputs[base_key], outputs[key]
        if len(a) != len(b):
            comparisons.append({"vs": key, "width_mismatch": True})
            continue
        deltas = [abs(x - y) for x, y in zip(a, b)]
        comparisons.append({"vs": key, "bitwise_equal": outputs[base_key].tobytes() == outputs[key].tobytes(),
                            "max_abs_delta": max(deltas), "changed_values": sum(d != 0 for d in deltas)})
    # base -> base first pair is the engine's own scatter; alpha=0 -> base must fall in it.
    results["logits_compare"] = comparisons
    if single:
        inputs = [(directory / f"{index:02d}-{name}.input.u16").read_bytes()
                  for index, name in enumerate(cases)]
        after = directory / "01-patch.after.f32"
        if not after.is_file() or after.read_bytes() != donor.read_bytes():
            raise RuntimeError("The projection patch did not record the requested donor.")
        results["projection"] = {
            "operation": args.projection_operation, "layer": args.projection_layer,
            "position": args.projection_position,
            "donor_sha256": hashlib.sha256(donor.read_bytes()).hexdigest(),
            "inputs_equal": inputs[0] == inputs[1] == inputs[2],
            "rollback_logits_equal": comparisons[-1]["bitwise_equal"],
            "self_donor_logits_equal": comparisons[0]["bitwise_equal"] if not args.projection_donor else None,
        }
    if args.circuit_plan:
        from circuit_trials import describe_measurements, evaluate_contrasts
        margins = {entry["case"]: entry.get("logit_margin") for entry in results["cases"]}
        results["circuit"] = {
            "plan_sha256": hashlib.sha256(args.circuit_plan.read_bytes()).hexdigest(),
            "prefill_chunk_requested": args.prefill_chunk,
            "prefill_chunk_enforced": not bool(args.hot_server),
            "targets": targets,
            "arms": list(arms),
            "rollback_logits_equal": comparisons[-1]["bitwise_equal"],
            "contrasts": evaluate_contrasts(contrasts, margins) if args.margin_tokens else {},
            "controlled": comparisons[-1]["bitwise_equal"],
            "baseline_output_tokens_equal": tokens_out[keys[0]] == tokens_out[keys[-1]],
            "baseline_logit_drift_max_abs": comparisons[-1].get("max_abs_delta"),
            "site_measurements": describe_measurements(directory, targets, arms, contrasts),
        }
    if factored:
        results["factored"] = {
            "layer": args.factored_layer,
            "proposal_sha256": hashlib.sha256(args.factored_proposal.read_bytes()).hexdigest(),
            "rollback_logits_equal": comparisons[-1]["bitwise_equal"],
            "changes_first_logits": not comparisons[0]["bitwise_equal"],
        }
    results["min_available_gib"] = engine.lowest_gib if engine else None
    (directory / "result.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(directory)
    for entry, comp in zip(results["cases"][1:], comparisons):
        print(f"{entry['index']:02d} {entry['case']:<5} selfedit={entry['selfedit']:<6} "
              f"bits={comp.get('bitwise_equal')} max|d|={comp.get('max_abs_delta')} "
              f"changed={comp.get('changed_values')} probe={entry['probe_executions']} "
              f"tokens={entry['tokens']}")


if __name__ == "__main__":
    main()
