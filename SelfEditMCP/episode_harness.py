"""Drive the real SelfEdit MCP server with the resident Qwen4 model, end to end.

Two moving parts, both real:

* ``MCPClient`` speaks newline-delimited JSON-RPC to ``server.py`` over stdio
  (initialize -> tools/list -> tools/call).  Nothing is imported in-process, so a
  passing episode is evidence that the shipped server surface works.
* ``Episode`` runs the model against the lease engine's OpenAI-compatible
  endpoint and forces exactly one JSON action per turn.  Every turn, every tool
  argument and every observation lands in the transcript, so causality (logits
  before vs after) is recorded rather than described.

Usage:
    python episode_harness.py --scenario selfedit --out trials/harness/selfedit.json
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
PY = str(Path(sys.executable))


class MCPError(RuntimeError):
    pass


class MCPClient:
    """Minimal MCP stdio client: newline-delimited JSON-RPC 2.0."""

    def __init__(self, script: Path, timeout: float = 1800.0):
        self.timeout = timeout
        self.proc = subprocess.Popen(
            [PY, str(script)],
            cwd=str(script.parent),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._id = 0
        self.server_info = {}

    def _send(self, payload: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()

    def _read(self) -> dict:
        assert self.proc.stdout is not None
        line = self.proc.stdout.readline()
        if not line:
            err = ""
            if self.proc.stderr is not None:
                try:
                    err = self.proc.stderr.read()[-2000:]
                except Exception:
                    pass
            raise MCPError(f"server closed the stream. stderr tail:\n{err}")
        return json.loads(line)

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        deadline = time.time() + self.timeout
        while time.time() < deadline:
            reply = self._read()
            if reply.get("id") != self._id:
                continue
            if "error" in reply:
                raise MCPError(f"{method}: {reply['error']}")
            return reply["result"]
        raise MCPError(f"{method}: timed out after {self.timeout}s")

    def initialize(self) -> dict:
        self.server_info = self.request(
            "initialize",
            {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "episode-harness", "version": "1.0"}},
        )
        return self.server_info

    def tools(self) -> list[dict]:
        return self.request("tools/list")["tools"]

    def call(self, name: str, arguments: dict) -> dict:
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        text = "".join(c.get("text", "") for c in result.get("content", []) if isinstance(c, dict))
        if result.get("isError"):
            return {"error": text}
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"raw": text}

    def close(self) -> None:
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


SYSTEM = """You are the agent operating a self-edit control server. You act by replying with exactly one JSON object per turn and nothing else - no prose, no markdown fence.

Available actions are the server's own tools; each turn pick one:
{"tool": "<name>", "args": {<arguments matching that tool's inputSchema>}}

When the task is finished, reply:
{"final": "<short report>"}

Rules:
- one JSON object per turn, nothing outside it;
- use only the tools listed below, with argument names exactly as given;
- file paths are absolute Windows paths, forward slashes;
- report numbers you actually received from tool output, never from memory;
- if a tool returns {"error": ...}, adapt instead of repeating the same call."""


def _extract_json(text: str) -> dict | None:
    """First balanced {...} in the reply, tolerating prose or fences around it."""
    start = text.find("{")
    while start != -1:
        depth, in_str, esc = 0, False, False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[start : i + 1])
                    except json.JSONDecodeError:
                        break
                    if isinstance(obj, dict):
                        return obj
                    break
        start = text.find("{", start + 1)
    return None


def _native_tool_call(text: str) -> dict | None:
    """Qwen-style <tool_call>{"name":..., "arguments":...} or <function=..><parameter=..>."""
    m = re.search(r"<tool_call>\s*(.*?)\s*</tool_call>", text, re.S)
    if not m:
        return None
    body = m.group(1)
    inner = _extract_json(body)
    if inner:
        name = inner.get("name") or inner.get("tool") or inner.get("function")
        args = inner.get("arguments") or inner.get("args") or {}
        if isinstance(args, str):
            args = _extract_json(args) or {}
        if isinstance(name, str):
            return {"tool": name, "args": args if isinstance(args, dict) else {}}
    fm = re.search(r"<function=([A-Za-z0-9_]+)>(.*?)</function>", body, re.S)
    if fm:
        args = {}
        for key, value in re.findall(r"<parameter=([A-Za-z0-9_]+)>(.*?)</parameter>", fm.group(2), re.S):
            value = value.strip()
            parsed = _extract_json(value)
            if parsed is not None:
                args[key] = parsed
            else:
                low = value.lower()
                if low in ("true", "false"):
                    args[key] = low == "true"
                elif re.fullmatch(r"-?\d+", value):
                    args[key] = int(value)
                else:
                    args[key] = value
        return {"tool": fm.group(1), "args": args}
    return None


def parse_action(text: str) -> dict | None:
    """Accept the requested JSON object, a Qwen <tool_call> block, or an OpenAI tool_calls shape."""
    obj = _extract_json(text)
    if obj and "final" in obj and not obj.get("tool"):
        return {"final": obj["final"]}
    if obj and isinstance(obj.get("tool") or obj.get("name"), str):
        args = obj.get("args") if "args" in obj else obj.get("arguments", {})
        if isinstance(args, str):
            args = _extract_json(args) or {}
        return {"tool": obj.get("tool") or obj["name"], "args": args if isinstance(args, dict) else {}}
    return _native_tool_call(text)


class Episode:
    def __init__(self, base_url: str, model: str, api_key: str, client: MCPClient,
                 tool_names: list[str], max_steps: int = 14, max_tokens: int = 4096):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.client = client
        self.tool_names = tool_names
        self.max_steps = max_steps
        self.max_tokens = max_tokens
        self.transcript: list[dict] = []

    def _tool_schemas(self) -> str:
        wanted = set(self.tool_names)
        blocks = []
        for tool in self.client.tools():
            if tool["name"] not in wanted:
                continue
            blocks.append(
                f"- {tool['name']}: {tool['description']}\n  inputSchema: {json.dumps(tool['inputSchema'])}"
            )
        missing = wanted - {t["name"] for t in self.client.tools()}
        if missing:
            raise MCPError(f"server does not expose: {sorted(missing)}")
        return "\n".join(blocks)

    def _chat(self, messages: list[dict]) -> str:
        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json={"model": self.model, "messages": messages, "temperature": 0.0,
                  "max_tokens": self.max_tokens, "top_p": 1.0},
            timeout=1800,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"] or ""

    def run(self, task: str, scenario: str) -> dict:
        system = f"{SYSTEM}\n\nTools:\n{self._tool_schemas()}"
        messages = [{"role": "system", "content": system}, {"role": "user", "content": task}]
        started = time.time()
        final = None
        for step in range(1, self.max_steps + 1):
            reply = self._chat(messages)
            action = parse_action(reply)
            entry = {"step": step, "raw": reply, "action": action}
            print(f"[step {step}] reply {len(reply)} chars -> "
                  f"{json.dumps(action)[:200] if action else 'UNPARSEABLE'}", flush=True)
            if action is None:
                print(f"[step {step}] RAW: {reply[:600]!r}", flush=True)
                entry["outcome"] = "unparseable"
                self.transcript.append(entry)
                messages.append({"role": "assistant", "content": reply})
                messages.append({"role": "user", "content": 'Reply with exactly one JSON object: {"tool": ...} or {"final": ...}.'})
                continue
            if "final" in action:
                entry["outcome"] = "final"
                final = action["final"]
                self.transcript.append(entry)
                break
            name, args = action.get("tool"), action.get("args") or {}
            if name not in self.tool_names:
                obs = {"error": f"unknown tool {name!r}; use one of {self.tool_names}"}
            else:
                t0 = time.time()
                try:
                    obs = self.client.call(name, args)
                except Exception as exc:  # transport-level failure still gets recorded
                    obs = {"error": f"{type(exc).__name__}: {exc}"}
                entry["elapsed_s"] = round(time.time() - t0, 2)
            entry["observation"] = obs
            entry["outcome"] = "tool"
            print(f"[step {step}] {name} -> {json.dumps(obs)[:240]}", flush=True)
            self.transcript.append(entry)
            messages.append({"role": "assistant", "content": reply})
            messages.append({"role": "user", "content": "observation: " + json.dumps(obs)[:6000]})
        else:
            final = "(step budget exhausted)"

        return {
            "scenario": scenario,
            "model": self.model,
            "base_url": self.base_url,
            "server": self.client.server_info.get("serverInfo", {}),
            "tools_exposed": len(self.client.tools()),
            "tools_offered": self.tool_names,
            "elapsed_s": round(time.time() - started, 1),
            "final": final,
            "turns": self.transcript,
        }


SCENARIOS = {
    "selfedit": {
        "tools": ["route_select", "answer_margin", "apply_factored_live"],
        "task": """Self-improvement run on your own output projections.

Context: the boolean question whose token IDs are in
C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/max_ex0.tokens
has D as your bare answer and E as the correct one. Your own correct reasoning trace for the same
question is in C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens
and the edit library is C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/library.json

Do this, in order:
1. route_select on tokens_file=max_ex0.tokens, entries_file=library.json. Note the best entry and its layer.
2. answer_margin on donor_correct0.tokens to record the E and D logits BEFORE the edit.
3. apply_factored_live with that entry's proposal, its layer, enable=true.
4. answer_margin on the same file to record the E and D logits AFTER the edit.
5. apply_factored_live with the same proposal and layer, enable=false.

Then reply {"final": ...} with: the best entry name and layer, the E and D logits before and after,
whether the edit moved the trace toward E, and confirmation the factor is off.""",
    },
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="selfedit", choices=sorted(SCENARIOS))
    ap.add_argument("--base-url", default="http://127.0.0.1:8082/v1")
    ap.add_argument("--model", default="qwen4-35b-a3b-q4km")
    ap.add_argument("--api-key", default="local")
    ap.add_argument("--server", default=str(ROOT / "server.py"))
    ap.add_argument("--max-steps", type=int, default=14)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    spec = SCENARIOS[args.scenario]
    client = MCPClient(Path(args.server))
    try:
        client.initialize()
        ep = Episode(args.base_url, args.model, args.api_key, client, spec["tools"],
                     args.max_steps, args.max_tokens)
        result = ep.run(spec["task"], args.scenario)
    finally:
        client.close()

    out = Path(args.out) if args.out else ROOT / "trials" / "harness" / f"{args.scenario}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"turns={len(result['turns'])} elapsed={result['elapsed_s']}s tools_exposed={result['tools_exposed']}")
    print("final:", result["final"])
    for t in result["turns"]:
        act = t.get("action") or {}
        label = act.get("tool") or ("final" if "final" in act else t.get("outcome"))
        print(f"  {t['step']:>2}. {label} -> {json.dumps(t.get('observation'))[:220]}")
    print("transcript:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
