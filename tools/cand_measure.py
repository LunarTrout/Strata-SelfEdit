"""Measure one candidate adapter on a suite at a fixed reasoning effort — resumable.

The base leg is read from the per-case cache that `base_measure.py` filled (same prompt, same
key, same effort), so a candidate run pays only for its own generations.  Cases whose candidate
row already exists for this adapter + effort are skipped, which makes a long max-thinking run
safe to stop and resume.

Every row records the adapter hash the engine *confirmed* via `X-Strata-Adapter`; a row with
`applied` false means the engine never switched and the trial is void for that case.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--effort", default=None, help="engine reasoning_effort: xhigh|high|low|off")
    ap.add_argument("--max-seconds", type=float, default=3600)
    ap.add_argument("--only", default=None, help="comma separated case ids")
    ap.add_argument("--tag", default=None, help="result file suffix; defaults to adapter id")
    args = ap.parse_args()

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    cases = suite["cases"]
    if args.only:
        want = {x.strip() for x in args.only.split(",")}
        cases = [c for c in cases if c["id"] in want]
    tag = args.tag or args.adapter
    out = ROOT / "trials" / "harness" / f"cand-{args.suite}-{tag}.json"
    prev = {}
    if out.is_file():
        try:
            prev = {r["id"]: r for r in json.loads(out.read_text(encoding="utf-8")).get("rows", [])}
        except Exception:
            prev = {}
    cache_root = server.BENCH_ROOT / "cache"
    cache_dir = cache_root if not args.effort else cache_root / f"effort-{args.effort}"
    started = time.time()
    done = passed = failed = missing = 0
    rows = []
    for case in cases:
        if time.time() - started > args.max_seconds:
            print(f"[time] stop after {round(time.time() - started, 1)}s", flush=True)
            break
        if case["id"] in prev and not prev[case["id"]].get("error"):
            done += 1
            passed += 1 if prev[case["id"]]["ok"] else 0
            failed += 0 if prev[case["id"]]["ok"] else 1
            continue
        key = server._bench_key(case, args.effort)
        base_path = cache_dir / f"{key}.json"
        base_ok = None
        if base_path.is_file():
            b = json.loads(base_path.read_text(encoding="utf-8"))["result"]
            b_got = server._answer_line(b.get("content") or "")
            base_ok = (not b.get("error")) and server._norm_answer(b_got) == server._norm_answer(case["target"])
        else:
            missing += 1
        prompt = ("Answer the following problem. Show your work, then put only the final answer on "
                  "the last line, with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")
        cand = server._bench_chat(prompt, args.adapter, case.get("max_tokens", 1100), timeout=3600,
                                  _retries=4, effort=args.effort)
        got = server._answer_line(cand.get("content") or "")
        ok = (not cand.get("error")) and server._norm_answer(got) == server._norm_answer(case["target"])
        applied = cand.get("applied")
        applied_ok = bool(applied) and str(applied).strip() == str(args.adapter).strip()
        if cand.get("error") is None and not applied_ok:
            # the engine answered without confirming our hash -> this row is not evidence
            ok = False
        tok = (cand.get("usage") or {}).get("completion_tokens")
        done += 1
        passed += 1 if ok else 0
        failed += 0 if ok else 1
        rows.append({"id": case["id"], "ok": bool(ok), "base_ok": base_ok,
                     "delta": None if base_ok is None else int(bool(ok)) - int(bool(base_ok)),
                     "applied": applied, "applied_ok": applied_ok, "tokens": tok,
                     "elapsed_s": cand.get("elapsed_s"), "got": got, "target": case["target"],
                     "error": cand.get("error")})
        print(f"{'PASS' if ok else 'FAIL'} {case['id']:26s} base={'?' if base_ok is None else int(base_ok)} "
              f"tok={tok} el={cand.get('elapsed_s')} applied={cand.get('applied')}"
              f"{' err=' + str(cand['error'])[:60] if cand.get('error') else ''} | got={str(got)[:40]!r} "
              f"want={case['target'][:40]!r}", flush=True)
    for r in rows:
        prev[r["id"]] = r
    merged = sorted(prev.values(), key=lambda r: r["id"])
    out.write_text(json.dumps({"suite": args.suite, "effort": args.effort, "adapter": args.adapter,
                               "server": server.TRIAL_SERVER, "model": server.TRIAL_MODEL,
                               "passed": sum(1 for r in merged if r["ok"]),
                               "total": len(merged), "rows": merged, "ts": time.time()},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[suite] {args.suite} effort={args.effort} adapter={args.adapter} seen={done} pass={passed} "
          f"fail={failed} base_missing={missing} remaining={len(cases) - done}", flush=True)
    print(f"[out] {out}", flush=True)


if __name__ == "__main__":
    main()
