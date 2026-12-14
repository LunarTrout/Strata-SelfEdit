"""Reproduce trial 8436d64f's one-step 'output limit exhausted' and find which parameter causes it.

Why this exists. That baseline died after ONE step with finish_reason length at 6 000 completion tokens
against a 48 000 wall, so the runner reported 'parent identity or effective budget not confirmed'. A plain
prompt on the same serve finished normally (stop at 1 576 tokens in 18 s), so the ceiling is not global --
something about xhigh reasoning is. This file sends the case's own task with the plan's own parameters and
reports finish_reason, usage and how many steps a single request takes, which separates three possibilities:
a per-request cap, a reasoning-budget cut, or the model simply thinking longer than before.

Usage:  python tools/repro-step-cap.py MANIFEST.json [--no-effort]
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

SERVER = "http://127.0.0.1:8083"


def first_case(manifest_path: Path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        entries.extend(group.get("cases") or [])
    return entries[0], (data.get("groups") or [{}])[0].get("defaults") or {}


def post(body) -> dict:
    request = urllib.request.Request(
        f"{SERVER}/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.loads(response.read().decode())


def main() -> int:
    manifest_path = Path(sys.argv[1])
    case, defaults = first_case(manifest_path)
    params = case.get("params") or defaults
    max_tokens = int(params.get("max_tokens") or 48000)
    # The driver asks for min(step_tokens, left) per request and step_tokens defaults to 320 (trials_runner
    # L320/L751), so a repro that sends the whole case ceiling answers a different question. --ask overrides
    # the PER-REQUEST allowance, which is what actually bounds each step in an episode.
    if "--ask" in sys.argv:
        max_tokens = int(sys.argv[sys.argv.index("--ask") + 1])
    # trials_runner injects reasoning_effort from the manifest level, so it is absent from case.params and
    # the first repro silently sent none -- which is why it finished with `stop` at 27 185 tokens while the
    # trial died at 6 000. An explicit flag makes that variable testable instead of inherited.
    forced = {}
    if "--effort" in sys.argv:
        forced["reasoning_effort"] = sys.argv[sys.argv.index("--effort") + 1]
    effort = forced.get("reasoning_effort") or params.get("reasoning_effort")
    use_effort = "--no-effort" not in sys.argv

    body = {"model": case.get("model") or "qwen4-35b-a3b-q4km",
            "messages": [{"role": "system", "content": "You are a precise coding agent."},
                         {"role": "user", "content": (case.get("input") or {}).get("task") or ""}],
            "max_tokens": max_tokens, "temperature": 0, "top_p": 1.0, "top_k": 20, "stream": False}
    if use_effort and effort:
        body["reasoning_effort"] = effort
        body["reasoning_budget_tokens"] = min(int(params.get("reasoning_budget_tokens") or max_tokens),
                                              max_tokens)

    started = time.time()
    reply = post(body)
    elapsed = time.time() - started
    usage = reply.get("usage") or {}
    choice = (reply.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    print(f"case              : {case.get('id')}")
    print(f"effort            : {body.get('reasoning_effort')} / budget {body.get('reasoning_budget_tokens')}")
    print(f"max_tokens asked  : {max_tokens}")
    print(f"finish_reason     : {choice.get('finish_reason')}")
    print(f"completion        : {usage.get('completion_tokens')} "
          f"(reasoning {(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')})")
    print(f"elapsed_s         : {elapsed:.1f}")
    print(f"content_chars     : {len(str(message.get('content') or ''))}")
    print(f"content head      : {str(message.get('content') or '')[:160]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
