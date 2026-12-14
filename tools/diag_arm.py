"""Diagnose empty-content generations: arm an entry, then make a tiny generation.

Prints the raw result dict so the failure mode (error string, no content, empty
choices, timeout) is visible instead of being reduced to tokens=None.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402
from episode_harness import MCPClient  # noqa: E402

entry_name = sys.argv[1] if len(sys.argv) > 1 else "boolean-0"
library = json.loads((ROOT / "trials/projection/library.json").read_text(encoding="utf-8"))
entry = next(e for e in library["entries"] if e["name"] == entry_name)
client = MCPClient(ROOT / "server.py")
client.initialize()

print("--- unarmed, 24 tokens", flush=True)
t = time.time()
r = server._bench_chat("Say the single word: ping.", None, 24)
print(round(time.time() - t, 1), "s |", json.dumps(r, ensure_ascii=False)[:600], flush=True)

print("--- arm on", flush=True)
res = client.call("apply_factored_live", {"proposal": entry["proposal"], "layer": entry["layer"], "enable": True})
print(json.dumps(res)[:400], flush=True)

print("--- armed, 24 tokens", flush=True)
t = time.time()
r = server._bench_chat("Say the single word: ping.", None, 24)
print(round(time.time() - t, 1), "s |", json.dumps(r, ensure_ascii=False)[:600], flush=True)

print("--- disarm", flush=True)
res = client.call("apply_factored_live", {"proposal": entry["proposal"], "layer": entry["layer"], "enable": False})
print(json.dumps(res)[:400], flush=True)

print("--- unarmed again, 24 tokens", flush=True)
t = time.time()
r = server._bench_chat("Say the single word: ping.", None, 24)
print(round(time.time() - t, 1), "s |", json.dumps(r, ensure_ascii=False)[:600], flush=True)
