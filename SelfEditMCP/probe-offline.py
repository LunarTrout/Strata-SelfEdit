"""Run isolated Strata with the same prompt and three adapter strengths."""
import argparse
from array import array
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parent
PORTABLE = ROOT.parent


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [
        (name, ctypes.c_uint64) for name in (
            "total_physical", "available_physical", "total_pagefile", "available_pagefile",
            "total_virtual", "available_virtual", "available_extended_virtual",
        )
    ]


def run_with_memory_guard(command, env, log):
    memory = MemoryStatus()
    memory.length = ctypes.sizeof(memory)
    available = ctypes.windll.kernel32.GlobalMemoryStatusEx
    available.argtypes = [ctypes.POINTER(MemoryStatus)]
    available.restype = ctypes.c_int
    if not available(ctypes.byref(memory)):
        raise OSError("Could not read Windows memory status.")
    lowest = memory.available_physical / (1 << 30)
    if lowest < 5:
        raise RuntimeError(f"Only {lowest:.2f} GiB available RAM before launch.")
    with subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT) as process:
        deadline = time.monotonic() + 300
        low_streak = 0
        try:
            while process.poll() is None:
                if not available(ctypes.byref(memory)):
                    raise OSError("Could not read Windows memory status.")
                free_gib = memory.available_physical / (1 << 30)
                lowest = min(free_gib, lowest)
                low_streak = low_streak + 1 if free_gib < 5 else 0
                if low_streak >= 3:
                    raise RuntimeError(f"Stopped test below 5 GiB available RAM ({free_gib:.2f} GiB).")
                if time.monotonic() > deadline:
                    raise TimeoutError("Offline Strata case exceeded 300 seconds.")
                time.sleep(2)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        if process.returncode:
            raise subprocess.CalledProcessError(process.returncode, command)
    return lowest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapter_id")
    parser.add_argument("prompt_tokens", type=Path)
    parser.add_argument("--reference", action="store_true",
                        help="Disable the SM70 speed profile, PCIe miss dispatch and prompt CPU sharing.")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{24}", args.adapter_id):
        parser.error("Expected a candidate ID from write_adapter.")
    raw = (ROOT / "adapters" / (args.adapter_id + ".json")).read_text(encoding="utf-8").rstrip("\n")
    if hashlib.sha256(raw.encode()).hexdigest()[:24] != args.adapter_id:
        parser.error("Adapter hash mismatch.")
    adapter = json.loads(raw)
    match = re.fullmatch(r"blk\.(\d+)\.attn_output\.weight", adapter["tensor"])
    if not match or adapter["parent"] is not None or not adapter["alpha"]:
        parser.error("This offline hook accepts one nonzero QSA output adapter with no parent.")
    engine = ROOT / "strata-test-build/strata.exe"
    if not engine.is_file():
        parser.error("The experimental Strata executable is missing.")
    gpu_query = shutil.which("nvidia-smi")
    if gpu_query is None:
        parser.error("Cannot check GPU availability.")
    usage = subprocess.check_output(
        [gpu_query, "--query-gpu=memory.used", "--format=csv,noheader,nounits"], text=True)
    visible_usage = usage.splitlines()
    if len(visible_usage) != 1 or int(visible_usage[0]) > 128:
        parser.error("Run only with the single NVIDIA GPU idle. The active engine is never stopped.")
    model = PORTABLE / "models/qwen4"
    profile = PORTABLE / "Strata/data/qwen4/expert-profile.bin"
    prompt = args.prompt_tokens.resolve(strict=True)
    if prompt.stat().st_size > 64 * 1024:
        parser.error("Use a short token file for the smoke test.")
    directory = ROOT / "trials" / ("smoke-" + uuid.uuid4().hex)
    directory.mkdir()
    direction = [0.0] * adapter["output_dim"]
    for index, value in adapter["unit_direction"]:
        direction[index] = value
    env = dict(os.environ, STRATA_L3_PF="1")
    env.pop("STRATA_SELFEDIT_FILE", None)
    if args.reference:
        env.update(STRATA_SM70_PERF="0", STRATA_L3_PF="0", STRATA_PREFILL_CPU_SHARE="0", CUBLAS_WORKSPACE_CONFIG=":4096:8")
    command = [str(engine), "--gpu", "0", "--pack", str(model / "pack"),
               "--native", str(model / "Qwen4-35B-A3B-trunk40.gguf"),
               "--ple-gguf", str(model / "Qwen4-35B-A3B-ple.gguf"), "--ple-io", "direct",
               "--kv", "int8", "--max-context", "8192", "--prefill", "1024", "--spec", "6",
               "--spec-min-p", "0.7", "--pcie-frac", "0" if args.reference else "0.35",
               "--expert-cache", "128", "--adapt-every", "0",
               "--tokens-file", str(prompt), "--max-new", "8"]
    command.extend(["--expert-profile", str(profile)])
    first_logits = {}
    vectors = {}
    elapsed_seconds = {}
    minimum_available_gib = {}
    for case, alpha in [("base", None), ("zero", 0), ("edited", adapter["alpha"])]:
        case_env = env.copy()
        if alpha is not None:
            config = directory / (case + ".txt")
            config.write_text(f"{match[1]} {len(direction)} {alpha}\n" +
                              " ".join(map(str, direction)) + "\n", encoding="ascii")
            case_env["STRATA_SELFEDIT_FILE"] = str(config)
        logits = directory / (case + ".logits")
        case_env["STRATA_DUMP_FIRST_LOGITS"] = str(logits)
        started = time.monotonic()
        with (directory / (case + ".log")).open("wb") as log:
            minimum_available_gib[case] = run_with_memory_guard(command, case_env, log)
        elapsed_seconds[case] = round(time.monotonic() - started, 2)
        if not logits.is_file() or logits.stat().st_size == 0 or logits.stat().st_size % 4:
            raise RuntimeError(f"Missing or invalid native first logits for {case}. See {directory}")
        payload = logits.read_bytes()
        first_logits[case] = hashlib.sha256(payload).hexdigest()
        vectors[case] = array("f")
        vectors[case].frombytes(payload)
        if not all(map(math.isfinite, vectors[case])):
            raise RuntimeError(f"Nonfinite logits from {case}. See {directory}")
        if len(vectors[case]) != len(vectors["base"]):
            raise RuntimeError(f"Inconsistent logits width for {case}. See {directory}")
    deltas = [abs(base - edited) for base, edited in zip(vectors["base"], vectors["edited"])]
    noise = [abs(base - zero) for base, zero in zip(vectors["base"], vectors["zero"])]
    result = {"adapter_id": args.adapter_id, "kind": "offline_engine_smoke",
              "reference_mode": args.reference, "zero_max_abs_delta": max(noise),
              "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(),
              "prompt_sha256": hashlib.sha256(prompt.read_bytes()).hexdigest(),
              "zero_matches_baseline": first_logits["base"] == first_logits["zero"],
              "nonzero_changes_first_logits": first_logits["base"] != first_logits["edited"],
              "first_logits_sha256": first_logits,
              "vocabulary": len(deltas), "edited_logits_changed": sum(delta != 0 for delta in deltas),
              "max_abs_delta": max(deltas), "elapsed_seconds": elapsed_seconds,
              "minimum_available_gib": minimum_available_gib}
    (directory / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(directory)
    print(json.dumps(result))
    if not result["zero_matches_baseline"] or not result["nonzero_changes_first_logits"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

