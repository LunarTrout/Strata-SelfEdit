"""Retest one bench case end-to-end, generation included, under whatever arm is live.

Unlike quick_eval this does not consult the base cache: it just asks the resident
engine for a full Max-Thinking answer and grades it with the shared grader.  Run it
before / after an apply_factored_live to get a paired, generation-level verdict.

Usage: python tools/case_retest.py <case-id> [--suite bbeh-hard-mt] [--tag before]
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("case")
ap.add_argument("--suite", default="bbeh-hard-mt")
ap.add_argument("--tag", default="run")
ap.add_argument("--max-tokens", type=int, default=None)
args = ap.parse_args()

data = json.loads((server.BENCH_ROOT / (args.suite + ".json")).read_text(encoding="utf-8"))
case = next(c for c in data["cases"] if c["id"] == args.case)
budget = args.max_tokens or case.get("max_tokens", 1100)
prompt = ("Answer the following problem. Show your work, then put only the final answer on the last line, "
          "with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")

started = time.time()
result = server._bench_chat(prompt, None, budget)
content = result.get("content") or ""
answer = server._answer_line(content)
ok = (not result.get("error")) and server._norm_answer(answer) == server._norm_answer(case["target"])
row = {"case": case["id"], "tag": args.tag, "ok": ok, "answer": answer, "target": case["target"],
       "budget": budget, "error": result.get("error"),
       "completion_tokens": (result.get("usage") or {}).get("completion_tokens"),
       "elapsed_s": result.get("elapsed_s", round(time.time() - started, 1)),
       "tail": content[-400:], "ts": time.time()}
out = ROOT / "trials" / "harness" / ("retest-" + args.case + ".jsonl")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("a", encoding="utf-8") as handle:
    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print(f"[{args.tag}] {case['id']} ok={ok} tok={row['completion_tokens']} {row['elapsed_s']}s "
      f"answer={answer[:60]!r} target={case['target'][:60]!r} err={row['error']}", flush=True)
print(f"tail={content[-200:]!r}", flush=True)
