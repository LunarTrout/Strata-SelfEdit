"""Paired generation-level test of one library entry on one bench case.

base -> apply entry -> after -> disable -> verify restore.  Generations are real,
Max-Thinking budget from the suite, all four graded by the shared grader.  A win must
show up in `after` while `base` fails, and the restore run must return to failing
(otherwise the arm leaked and the number is worthless).

Usage: python tools/pair_test.py boolean-0 [--case boolean_expressions-0] [--suite bbeh-hard-mt]
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402
from episode_harness import MCPClient  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("entry")
ap.add_argument("--case", default="boolean_expressions-0")
ap.add_argument("--suite", default="bbeh-hard-mt")
ap.add_argument("--layer", type=int, default=None)
ap.add_argument("--arm", action="store_true", help="arm this entry first and test only the armed run")
args = ap.parse_args()

library = json.loads((ROOT / "trials/projection/library.json").read_text(encoding="utf-8"))
entry = next(e for e in library["entries"] if e["name"] == args.entry)
layer = args.layer if args.layer is not None else entry["layer"]
data = json.loads((server.BENCH_ROOT / (args.suite + ".json")).read_text(encoding="utf-8"))
case = next(c for c in data["cases"] if c["id"] == args.case)
prompt = ("Answer the following problem. Show your work, then put only the final answer on the last line, "
          "with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")

client = MCPClient(ROOT / "server.py")
client.initialize()
log = []


def run(tag):
    started = time.time()
    result = server._bench_chat(prompt, None, case.get("max_tokens", 1100))
    content = result.get("content") or ""
    answer = server._answer_line(content)
    ok = (not result.get("error")) and server._norm_answer(answer) == server._norm_answer(case["target"])
    row = {"tag": tag, "ok": ok, "answer": answer, "target": case["target"],
           "tokens": (result.get("usage") or {}).get("completion_tokens"),
           "elapsed_s": result.get("elapsed_s", round(time.time() - started, 1)),
           "error": result.get("error"), "tail": content[-300:]}
    log.append(row)
    print(f"[{tag:6s}] ok={ok} tok={row['tokens']} {row['elapsed_s']}s answer={answer[:50]!r} err={row['error']}", flush=True)
    return row


def arm(enable):
    res = client.call("apply_factored_live", {"proposal": entry["proposal"], "layer": layer, "enable": enable})
    print(f"  arm(enable={enable}) -> {json.dumps(res)[:300]}", flush=True)


if args.arm:
    arm(True)
    run("armed")
else:
    run("base")
    arm(True)
    try:
        run("after")
    finally:
        arm(False)
    run("restore")

out = ROOT / "trials/harness" / f"pair-{args.entry}-{args.case}.json"
out.write_text(json.dumps({"entry": entry, "layer": layer, "case": case["id"],
                           "rows": log, "ts": time.time()}, indent=1, ensure_ascii=False), encoding="utf-8")
print("saved", out, flush=True)
