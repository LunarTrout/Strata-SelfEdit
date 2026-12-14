"""Engine-side lease check: adapter identity must drop the cached conversation.

Requests (one process, --prompt-cache 6 so prefix reuse is live):
    base1 -> base2 (reuse) -> adapter -> base3
The adapter switch must log "adapter identity ... dropped ..." and read from token 0;
base3 must return to the exact base1 logits, not reuse the adapter's K/V.
"""
import ctypes
import hashlib
import json
from array import array
import math
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading
import time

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


def main():
    adapter_id = sys.argv[1]
    raw = (ROOT / "adapters" / (adapter_id + ".json")).read_text(encoding="utf-8").rstrip("\n")
    if hashlib.sha256(raw.encode()).hexdigest()[:24] != adapter_id:
        sys.exit("adapter hash mismatch")
    adapter = json.loads(raw)
    match = re.fullmatch(r"blk\.(\d+)\.attn_output\.weight", adapter["tensor"])
    if not match:
        sys.exit("unsupported tensor")
    width = adapter["output_dim"]
    layer = int(match.group(1))
    direction = [0.0] * width
    for index, value in adapter["unit_direction"]:
        direction[index] = value
    ids = [int(v) for v in re.split(r"[\s,]+",
                                    (ROOT / "engine-hook/probe-prompt.tokens").read_text().strip()) if v]
    out = ROOT / "trials" / ("lease-" + hashlib.sha256(os.urandom(16)).hexdigest()[:16])
    out.mkdir(parents=True)
    startup = out / "startup.cfg"
    startup.write_text(f"{layer} {width} 0\n" + " ".join(map(str, direction)) + "\n", encoding="ascii")
    active = out / "active.cfg"
    active.write_text(f"{layer} {width} {adapter['alpha']}\n" + " ".join(map(str, direction)) + "\n", encoding="ascii")

    model = PORTABLE / "models/qwen4"
    profile = PORTABLE / "Strata/data/qwen4/expert-profile.bin"
    env = dict(os.environ, STRATA_L3_PF="1", STRATA_SELFEDIT_ALLOW_SERVE="1",
               STRATA_SELFEDIT_FILE=str(startup), STRATA_STATE_HASH="1",
               STRATA_PREFILL_CPU_SHARE="0")
    cmd = [str(ENGINE), "--gpu", "0", "--pack", str(model / "pack"),
           "--native", str(model / "Qwen4-35B-A3B-trunk40.gguf"),
           "--ple-gguf", str(model / "Qwen4-35B-A3B-ple.gguf"), "--ple-io", "direct",
           "--kv", "int8", "--max-context", "8192", "--prefill", "1024",
           "--spec", "6", "--spec-min-p", "0.7", "--pcie-frac", "0.35",
           "--expert-cache", "128", "--adapt-every", "0", "--expert-profile", str(profile),
           "--suffix-draft", "0", "--lookup-max-t", "0", "--serve", "--prompt-cache", "6"]
    log = (out / "engine.log").open("wb")
    proc = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log)
    q = queue.Queue()

    def reader():
        for raw_line in iter(proc.stdout.readline, b""):
            q.put(raw_line.decode("utf-8", "replace").rstrip("\r\n"))
        q.put(None)
    threading.Thread(target=reader, daemon=True).start()
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        try:
            line = q.get(timeout=0.5)
        except queue.Empty:
            continue
        if line is None:
            sys.exit("engine closed stdout")
        if line.startswith("READY"):
            break
    else:
        sys.exit("no READY")
    cases = [("base1", "off", None, "prompt"), ("base2", "off", None, "continuation"),
             ("adapter", adapter_id, str(active), "continuation"), ("base3", "off", None, "prompt")]
    results = []
    first_tokens = []
    try:
        for name, ident, cfg, prompt_kind in cases:
            prefix = out / name
            keys = f"adapter={ident} "
            if cfg is not None:
                keys += f"selfedit_cfg={cfg} "
            else:
                keys += "selfedit=off "
            use_ids = ids + first_tokens if prompt_kind == "continuation" and first_tokens else ids
            line = f"GEN 8 {keys}dump_first_logits={prefix}.logits {','.join(map(str, use_ids))}"
            proc.stdin.write((line + "\n").encode())
            proc.stdin.flush()
            produced = []
            resume_seen = None
            end = time.monotonic() + 240
            done = None
            while time.monotonic() < end:
                try:
                    reply = q.get(timeout=0.5)
                except queue.Empty:
                    continue
                if reply is None:
                    sys.exit("engine died during " + name)
                if reply.startswith("RESUME "):
                    resume_seen = int(reply.split()[1])
                if reply.startswith("T "):
                    produced.append(int(reply.split()[1]))
                if reply.startswith("DONE") or reply.startswith("ERR"):
                    done = reply
                    break
            if done is None or done.startswith("ERR"):
                sys.exit(f"{name}: {done}")
            if name == "base1":
                first_tokens = produced[:8]
            payload = Path(str(prefix) + ".logits").read_bytes()
            vector = array("f")
            vector.frombytes(payload)
            if not all(map(math.isfinite, vector)):
                sys.exit(name + ": non-finite logits")
            done_fields = done.split()
            results.append({"case": name, "done": done, "tokens": produced,
                            "sha256": hashlib.sha256(payload).hexdigest(),
                            "resume": resume_seen, "prompt_tokens": len(use_ids),
                            "reused": int(done_fields[8]) if len(done_fields) > 8 else None,
                            "vector": vector})
            print(name, "prompt", len(use_ids), "RESUME", resume_seen,
                  "DONE-reused", results[-1]["reused"], "sha", results[-1]["sha256"][:16],
                  "tokens", produced, flush=True)
    finally:
        try:
            proc.stdin.write(b"QUIT\n")
            proc.stdin.flush()
        except Exception:
            pass
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
    base = results[0]["vector"]
    for item in results[1:]:
        if item["case"] not in ("base3",):
            continue
        if len(item["vector"]) != len(base):
            print(item["case"], "width mismatch")
            continue
        delta = max(abs(a - b) for a, b in zip(base, item["vector"]))
        changed = sum(a != b for a, b in zip(base, item["vector"]))
        print(item["case"], "vs base1: max|d|", delta, "changed", changed)
    by = {r["case"]: r for r in results}
    print("reuse seen:", by["base2"]["resume"], "after adapter switch:", by["adapter"]["resume"],
          "after switch back:", by["base3"]["resume"])
    log_text = (out / "engine.log").read_text(errors="replace")
    print("identity drops:", log_text.count("adapter identity"))
    print(out)


if __name__ == "__main__":
    main()
