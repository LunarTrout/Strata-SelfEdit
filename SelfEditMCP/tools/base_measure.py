"""Fill the per-case parent (base) cache for a suite — resumable, one case at a time.

The prompt, cache key and cache payload are byte-identical to server.quick_eval's base leg,
so a later candidate screening pays for the candidate leg only.  Every finished case is
durably on disk, which makes the measurement safe to run in short chunks.

A non-default `--effort` (e.g. `xhigh` = max thinking) selects its own cache directory and its
own result file, so a max-thinking leg can never be confused with the engine-default leg.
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
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--effort", default=None, help="engine reasoning_effort: xhigh|high|low|off")
    ap.add_argument("--max-seconds", type=float, default=380)
    ap.add_argument("--only", default=None, help="comma separated case ids")
    ap.add_argument("--tag", default=None, help="result file suffix; defaults to effort or 'default'")
    args = ap.parse_args()

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    cases = suite["cases"]
    if args.only:
        want = {x.strip() for x in args.only.split(",")}
        cases = [c for c in cases if c["id"] in want]
    cache_root = server.BENCH_ROOT / "cache"
    cache_dir = cache_root if not args.effort else cache_root / f"effort-{args.effort}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    started = time.time()
    done = passed = failed = skipped = 0
    rows = []
    for case in cases:
        if time.time() - started > args.max_seconds:
            print(f"[time] stop after {round(time.time() - started, 1)}s", flush=True)
            break
        key = server._bench_key(case, args.effort)
        path = cache_dir / f"{key}.json"
        if path.is_file():
            base = json.loads(path.read_text(encoding="utf-8"))["result"]
            cached = True
        else:
            prompt = ("Answer the following problem. Show your work, then put only the final answer on "
                      "the last line, with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")
            base = server._bench_chat(prompt, None, case.get("max_tokens", 1100), timeout=3600,
                                      _retries=4, effort=args.effort)
            cached = False
            if not base.get("error"):
                path.write_text(json.dumps({"case": case["id"], "result": base}, ensure_ascii=False) + "\n",
                                encoding="utf-8")
            skipped += 0 if not base.get("error") else 1
        got = server._answer_line(base.get("content") or "")
        ok = (not base.get("error")) and server._norm_answer(got) == server._norm_answer(case["target"])
        soft = (not ok) and server._norm_answer(got.strip().strip("<>[]{}")) == server._norm_answer(case["target"])
        tok = (base.get("usage") or {}).get("completion_tokens")
        done += 1
        passed += 1 if ok else 0
        failed += 0 if ok else 1
        rows.append({"id": case["id"], "ok": bool(ok), "lenient_ok": bool(ok or soft), "tokens": tok,
                     "max_tokens": case.get("max_tokens"), "finish": base.get("finish"),
                     "truncated": bool(tok and case.get("max_tokens") and tok >= int(case["max_tokens"]) - 20)
                                  or base.get("finish") == "length",
                     "elapsed_s": base.get("elapsed_s"), "got": got, "target": case["target"],
                     "error": base.get("error")})
        print(f"{'PASS' if ok else ('SOFT' if soft else 'FAIL')} {case['id']:26s} tok={tok} el={base.get('elapsed_s')} "
              f"{'cached' if cached else 'new'}"
              f"{' err=' + str(base['error'])[:60] if base.get('error') else ''} | got={str(got)[:40]!r} "
              f"want={case['target'][:40]!r}", flush=True)
    tag = args.tag or (args.effort or "default")
    out = ROOT / "trials" / "harness" / f"base-{args.suite}-{tag}.json"
    prev = {}
    if out.is_file():
        try:
            prev = {r["id"]: r for r in json.loads(out.read_text(encoding="utf-8")).get("rows", [])}
        except Exception:
            prev = {}
    for r in rows:
        prev[r["id"]] = r
    merged = sorted(prev.values(), key=lambda r: r["id"])
    out.write_text(json.dumps({"suite": args.suite, "effort": args.effort, "tag": tag,
                               "server": server.TRIAL_SERVER, "model": server.TRIAL_MODEL,
                               "passed": sum(1 for r in merged if r["ok"]),
                               "lenient_passed": sum(1 for r in merged if r.get("lenient_ok")),
                               "total": len(merged), "rows": merged, "ts": time.time()},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[suite] {args.suite} effort={args.effort} seen={done} pass={passed} "
          f"soft={sum(1 for r in rows if r['lenient_ok'] and not r['ok'])} fail={failed} err={skipped} "
          f"remaining={len(cases) - done}", flush=True)
    print(f"[out] {out}", flush=True)


if __name__ == "__main__":
    main()
