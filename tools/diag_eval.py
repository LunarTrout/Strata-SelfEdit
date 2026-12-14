"""Diagnose why quick_eval's candidate call gets WinError 10061 while a direct
urlopen with the same adapter header succeeds.

Prints, from inside the MCP subprocess (not our shell):
  * the effective TRIAL_SERVER (via plan_trial's runtime string),
  * one single-case quick_eval row with its raw candidate_error,
then repeats the identical POST in this process to compare.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from episode_harness import MCPClient  # noqa: E402

ADAPTER = "9575afc54d60dd35b874a61d"

client = MCPClient(ROOT / "server.py")
client.initialize()
try:
    plan = client.request("tools/call", {"name": "plan_trial", "arguments": {"adapter_id": ADAPTER}})
    data = plan.get("structuredContent") or json.loads(plan["content"][0]["text"])
    print("mcp runtime:", data.get("runtime"), flush=True)

    res = client.request("tools/call", {"name": "quick_eval",
                                        "arguments": {"adapter_id": ADAPTER, "suite": "bbeh-hard-mt",
                                                      "max_cases": 1, "max_seconds": 900}})
    data = res.get("structuredContent") or json.loads(res["content"][0]["text"])
    row = (data.get("rows") or [{}])[0]
    print("mcp row:", json.dumps(row, ensure_ascii=False)[:600], flush=True)
finally:
    client.proc.kill()

# Same POST from this process, same budget as the cached base case.
sys.path.insert(0, str(ROOT))
import server  # noqa: E402

print("local TRIAL_SERVER:", server.TRIAL_SERVER, flush=True)
suite = json.loads((server.BENCH_ROOT / "bbeh-hard-mt.json").read_text(encoding="utf-8"))
case = suite["cases"][0]
prompt = ("Answer the following problem. Show your work, then put only the final answer on the last line, "
          "with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")
t = time.time()
out = server._bench_chat(prompt, ADAPTER, 96, timeout=240)
print("local 96-token:", json.dumps({k: out.get(k) for k in ("error", "applied", "elapsed_s")},
                                    ensure_ascii=False),
      "tokens", (out.get("usage") or {}).get("completion_tokens"), round(time.time() - t, 1), flush=True)
