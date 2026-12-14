"""Call one projection tool through the shipped stdio surface against a chosen engine."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from episode_harness import MCPClient  # noqa: E402

tool = sys.argv[1]
args = json.loads(sys.argv[2])
server = os.environ.get("STRATA_SELFEDIT_SERVER", "http://127.0.0.1:8082")
client = MCPClient(Path(__file__).resolve().parent.parent / "server.py")
info = client.initialize()
out = {"server": server, "serverInfo": info, "tool": tool, "args": args}
try:
    out["result"] = client.call(tool, args)
except Exception as exc:  # noqa: BLE001
    out["error"] = f"{type(exc).__name__}: {exc}"
Path("trials/harness/tool_probe.json").write_text(json.dumps(out, indent=1)[:20000], encoding="utf-8")
print(json.dumps(out)[:1500])
