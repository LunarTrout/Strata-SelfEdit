"""Dump the shipped tool surface (names + first line of description) to a file."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from episode_harness import MCPClient  # noqa: E402

client = MCPClient(Path(__file__).resolve().parent.parent / "server.py")
client.initialize()
tools = client.tools()
rows = []
for t in tools:
    desc = (t.get("description") or "").strip().splitlines()
    rows.append({"name": t["name"], "desc": desc[0] if desc else "",
                 "required": (t.get("inputSchema") or {}).get("required", []),
                 "props": list(((t.get("inputSchema") or {}).get("properties") or {}).keys())})
Path("trials/harness/_tools_full.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
for r in rows:
    print(f"{r['name']:28s} {','.join(r['required']):40s} | {r['desc'][:110]}")
