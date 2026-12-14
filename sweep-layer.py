"""One layer of the SelfEdit sensitivity sweep.

Boots the lease server with a startup SelfEdit file for LAYER (alpha 0), measures three fixed
prompts on the parent, then leases an adapter on the same layer (same unit direction, alpha 1)
and measures the same prompts.  The difference between the two readings is this layer's causal
effect for that direction.
"""

import argparse
import json
import math
import random
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler

# Overridable so the sweep can run from another checkout; default keeps the current layout.
import os
ROOT = Path(os.environ.get("STRATA_PORTABLE_ROOT") or "C:/Users/epicc/Desktop/StrataPortable")
MCP = ROOT / "SelfEditMCP"
CONFIG = MCP / "lease-server" / "config-lease-8192.json"
LOGS = ROOT / "logs" / "selfedit" / "sweep"
PROMPTS = [
    "Write one sentence about a frozen river.",
    "What is 17 * 23? Answer with the number only.",
    "Write one sentence about a winter forest. Do not use the word 'gray'.",
]


def http(server, path, body=None, token=None, timeout=180):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = json.dumps(body).encode() if body is not None else None
    request = Request(server + path, data, headers, method="POST" if body is not None else "GET")
    opener = build_opener(ProxyHandler({}))
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")
    except URLError as exc:
        return 0, {"error": str(exc)}


def ask(server, prompt, n=64):
    status, payload = http(server, "/v1/chat/completions", {
        "model": "qwen4-35b-a3b-q4km",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": n, "temperature": 0, "top_p": 1.0, "top_k": 20})
    if status != 200:
        return {"error": f"HTTP {status}: {payload.get('error', payload)}"}
    message = (payload.get("choices") or [{}])[0].get("message") or {}
    return {"content": message.get("content") or "", "completion_tokens": payload["usage"]["completion_tokens"]}


def wait_ready(server, layer, deadline=180):
    end = time.time() + deadline
    while time.time() < end:
        status, payload = http(server, "/v1/adapter-leases/capabilities", timeout=5)
        if status == 200 and payload.get("engine_selfedit") and payload.get("engine_layer") == layer:
            return True
        time.sleep(2)
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--layer", type=int, required=True)
    parser.add_argument("--alpha", type=float, default=1.0)
    parser.add_argument("--direction", type=int, default=42)
    args = parser.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(args.direction)
    direction = [rnd.gauss(0, 1) for _ in range(2048)]
    norm = math.sqrt(sum(x * x for x in direction))
    direction = [x / norm for x in direction]
    startup = LOGS / f"layer-{args.layer}.cfg"
    startup.write_text(f"{args.layer} 2048 0\n" + " ".join(f"{x:.9g}" for x in direction) + "\n",
                       encoding="utf-8")
    config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    config["env"]["STRATA_SELFEDIT_FILE"] = str(startup)
    CONFIG.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

    # stop whatever is on 8082, then start with this layer's startup file
    subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                    "(Get-NetTCPConnection -LocalPort 8082 -State Listen -ErrorAction SilentlyContinue).OwningProcess "
                    "| ForEach-Object { Stop-Process -Id $_ -Force }"], capture_output=True, timeout=30)
    time.sleep(2)
    subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(MCP / "start-lease-server.ps1")], capture_output=True, timeout=30)
    if not wait_ready("http://127.0.0.1:8082", args.layer):
        print(json.dumps({"layer": args.layer, "error": "server did not report this layer"}))
        return 1

    # write the adapter artifact through the MCP so the store keeps its content-addressed format
    python = ROOT / "Strata/runtime/bin/python/python.exe"
    proc = subprocess.Popen([str(python), str(MCP / "server.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1)
    def mcp(obj):
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()
        return json.loads(proc.stdout.readline())
    mcp({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    reply = mcp({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
        "name": "write_adapter", "arguments": {
            "tensor": f"blk.{args.layer}.attn_output.weight", "alpha": args.alpha,
            "direction": [[i, direction[i]] for i in range(2048)],
            "hypothesis": f"Layer sweep: fixed random direction (seed {args.direction}), alpha {args.alpha}."}}})
    adapter_id = json.loads(reply["result"]["content"][0]["text"])["adapter_id"]
    proc.stdin.close()
    proc.wait(timeout=10)

    base = [ask("http://127.0.0.1:8082", p) for p in PROMPTS]
    status, payload = http("http://127.0.0.1:8082", "/v1/adapter-leases",
                           {"ttl_seconds": 20, "stack": [{"id": adapter_id,
                            "artifact": json.loads((MCP / "adapters" / (adapter_id + ".json")).read_text(encoding="utf-8"))}]})
    if status != 200:
        print(json.dumps({"layer": args.layer, "adapter": adapter_id,
                          "error": f"lease failed: HTTP {status} {payload}"}))
        return 1
    token = payload["lease_token"]
    edited = [ask("http://127.0.0.1:8082", p) for p in PROMPTS]
    http("http://127.0.0.1:8082", "/v1/adapter-leases", None, token)
    out = {"layer": args.layer, "adapter": adapter_id, "alpha": args.alpha, "pairs": []}
    for prompt, b, c in zip(PROMPTS, base, edited):
        out["pairs"].append({"prompt": prompt[:40], "base": b, "edit": c,
                             "changed": b.get("content") != c.get("content"),
                             "token_delta": (c.get("completion_tokens") or 0) - (b.get("completion_tokens") or 0)})
    print(json.dumps(out, ensure_ascii=False))
    (LOGS / f"layer-{args.layer}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
