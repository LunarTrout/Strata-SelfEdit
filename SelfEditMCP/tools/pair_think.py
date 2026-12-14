"""Paired base-vs-adapter probe on the live engine.

Why this exists: a trial bundles many cases into one pass/fail column, which
cannot tell a wrong answer from a leg that spent its whole budget thinking and
never concluded, nor an edit that fixes nothing from one that merely saves
tokens.  This harness runs one case twice -- base, then the same case with the
candidate adapter -- and records the verdict, the thinking-token cost and how
long each leg took.

The request shape follows trials_runner.run_case -- the case prompt goes in
verbatim (no wrapper), temperature 0, top_p 1.0, top_k 20 -- and the adapter is
pinned through the ``X-Strata-Adapter`` header, whose echo is recorded as
``applied``.  Grading uses the case oracle (regex) or quick_eval's
``_answer_line`` / ``_norm_answer``, so a probe verdict means what a trial
verdict means.
temperature=0: both legs are deterministic, so a difference is the adapter's.
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
SERVER = "http://127.0.0.1:8083"
MODEL = "qwen4-35b-a3b-q4km"

sys.path.insert(0, str(ROOT))
from server import _answer_line, _norm_answer  # noqa: E402 - the grader a trial uses

def ask(prompt, adapter_id=None, max_tokens=1100, effort=None, timeout=1800):
    headers = {"Content-Type": "application/json"}
    if adapter_id:
        headers["X-Strata-Adapter"] = adapter_id
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": int(max_tokens), "temperature": 0.0, "top_p": 1.0, "top_k": 20}
    if effort:
        body["reasoning_effort"] = str(effort)
    request = Request(SERVER + "/v1/chat/completions", json.dumps(body).encode(), headers, method="POST")
    started = time.time()
    try:
        with urlopen(request, timeout=timeout) as response:
            applied = response.headers.get("X-Strata-Adapter")   # the engine's own word on what ran
            payload = json.loads(response.read().decode("utf-8") or "{}")
    except Exception as exc:  # noqa: BLE001 - reported in the row, never raised
        raw = getattr(exc, "read", lambda: b"")()
        detail = raw[:300].decode("utf-8", "replace") if raw else ""
        return {"error": f"{type(exc).__name__}: {getattr(exc, 'code', '')} {detail}".strip(),
                "elapsed_s": round(time.time() - started, 1), "applied": None}
    choice = (payload.get("choices") or [{}])[0]
    usage = payload.get("usage") or {}
    message = choice.get("message") or {}
    return {"content": message.get("content") or "", "reasoning": message.get("reasoning_content") or "",
            "finish": choice.get("finish_reason"), "out_tokens": usage.get("completion_tokens"),
            "think_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "applied": applied, "elapsed_s": round(time.time() - started, 1)}


def passed(result, case):
    """Grade the way the case itself is graded by a trial.

    Two shapes exist in this repo: ``oracle.pattern`` (a regex the answer must
    match, used by the settle-* bundles) and a plain ``target`` graded through
    quick_eval's _answer_line/_norm_answer.  A truncated leg has no answer line
    and reads 'no-answer' -- a budget outcome, not a wrong answer.
    """
    if result.get("error"):
        return None, None
    content = result.get("content") or ""
    oracle = case.get("oracle") or {}
    if oracle.get("pattern"):
        hit = re.search(oracle["pattern"], content, re.M)
        return bool(hit), (hit.group(0) if hit else _answer_line(content) or "no-answer")[:80]
    target = case.get("target")
    line = _answer_line(content)
    if not line:
        return False, "no-answer"
    return _norm_answer(line) == _norm_answer(target), line[:80]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--bench", default="bench/bbeh23.json")
    ap.add_argument("--max-tokens", type=int, default=1100)
    ap.add_argument("--force-tokens", type=int, default=0,
                    help="override every case's max_tokens (truncation experiments)")
    ap.add_argument("--effort", default=None)
    ap.add_argument("--out", default="runs/pair.jsonl")
    args = ap.parse_args()

    bench = json.loads((ROOT / args.bench).read_text(encoding="utf-8"))
    if isinstance(bench, list):          # the settle-* bundles are a bare list of cases
        bench = {"cases": bench}
    pool = {c["id"]: c for c in bench.get("cases") or []}
    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    for cid in [c.strip() for c in args.cases.split(",") if c.strip()]:
        case = pool.get(cid)
        if case is None:
            print(f"{cid}: not in {args.bench}", flush=True)
            continue
        raw = case.get("input")
        prompt = raw.get("prompt") if isinstance(raw, dict) else raw   # verbatim, like trials_runner
        target = case.get("target") or (case.get("oracle") or {}).get("pattern")
        limit = int(args.force_tokens or case.get("max_tokens") or args.max_tokens)

        base = ask(prompt, None, limit, args.effort)
        base_ok, base_line = passed(base, case)
        cand = ask(prompt, args.adapter, limit, args.effort) if args.adapter else {}
        cand_ok, cand_line = passed(cand, case) if cand else (None, None)

        row = {"case": cid, "target": target, "max_tokens": limit, "effort": args.effort,
               "base": {"ok": base_ok, "line": base_line, "finish": base.get("finish"),
                        "out": base.get("out_tokens"), "think": base.get("think_tokens"),
                        "elapsed_s": base.get("elapsed_s"), "error": base.get("error")},
               "candidate": {"ok": cand_ok, "line": cand_line, "finish": cand.get("finish"),
                             "out": cand.get("out_tokens"), "think": cand.get("think_tokens"),
                             "elapsed_s": cand.get("elapsed_s"), "applied": cand.get("applied"),
                             "error": cand.get("error")} if cand else None}
        if cand:
            row["verdict"] = ("win" if cand_ok and not base_ok else "loss" if base_ok and not cand_ok
                              else "tie" if base_ok and cand_ok else
                              "unknown" if base.get("error") or cand.get("error") else "both_failed")
            row["think_delta"] = (cand.get("think_tokens") or 0) - (base.get("think_tokens") or 0)
        with out_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(json.dumps(row, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    sys.exit(main())
