"""Measure the bare parent on a bench suite and fill quick_eval's base cache.

Same code path quick_eval uses (_bench_chat / _bench_key / _norm_answer), so an
adapter screening afterwards reuses these immutable base results instead of
re-running the parent.  Prints one row per case plus a final score line.

Usage: python tools/baseline_suite.py [suite] [--limit N]
Env:   STRATA_TRIAL_SERVER (default http://127.0.0.1:8082)
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402

def ans(line):
    """Strip the answer wrapper the model adds: 'Final answer: X', '**X**', '`X`'."""
    import re as _re
    text = line.strip()
    text = _re.sub(r"(?i)^\W*final\s*answer\s*[:：]\s*", "", text)
    text = _re.sub(r"(?i)^\W*answer\s*[:：]\s*", "", text)
    return text.strip().strip("*_`").strip()


suite = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "bbeh-hard"
limit = None
if "--limit" in sys.argv:
    limit = int(sys.argv[sys.argv.index("--limit") + 1])

data = json.loads((server.BENCH_ROOT / (suite + ".json")).read_text(encoding="utf-8"))
cases = data.get("cases") or []
if limit:
    cases = cases[:limit]
cache_dir = server.BENCH_ROOT / "cache"
cache_dir.mkdir(parents=True, exist_ok=True)

print(f"suite={suite} cases={len(cases)} server={server.TRIAL_SERVER} model={server.TRIAL_MODEL}", flush=True)
passed = 0
rows = []
for case in cases:
    prompt = ("Answer the following problem. Show your work, then put only the final answer on the last line, "
              "with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")
    key = server._bench_key(case)
    path = cache_dir / (key + ".json")
    if path.is_file():
        base = json.loads(path.read_text(encoding="utf-8"))["result"]
        cached = True
    else:
        base = server._bench_chat(prompt, None, case.get("max_tokens", 1100))
        cached = False
        if not base.get("error"):
            path.write_text(json.dumps({"case": case["id"], "result": base}, ensure_ascii=False) + "\n", encoding="utf-8")
    content = (base.get("content") or "").strip()
    last = content.splitlines()[-1] if content else ""
    ok = (not base.get("error")) and server._norm_answer(ans(last)) == server._norm_answer(case["target"])
    passed += 1 if ok else 0
    rows.append({"case": case["id"], "ok": ok, "cached": cached, "error": base.get("error"),
                 "completion_tokens": (base.get("usage") or {}).get("completion_tokens"),
                 "elapsed_s": base.get("elapsed_s"), "tail": last[-80:]})
    print(f"[{case['id']:18s}] ok={ok} cached={cached} tok={(base.get('usage') or {}).get('completion_tokens')} "
          f"{base.get('elapsed_s')}s err={base.get('error')} tail={last[-70:]!r}", flush=True)

out = ROOT / "trials" / "harness" / f"baseline-{suite}.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"suite": suite, "server": server.TRIAL_SERVER, "model": server.TRIAL_MODEL,
                           "passed": passed, "total": len(rows), "rows": rows, "ts": time.time()},
                          indent=1, ensure_ascii=False), encoding="utf-8")
print(f"RESULT {passed}/{len(rows)} -> {out}")
