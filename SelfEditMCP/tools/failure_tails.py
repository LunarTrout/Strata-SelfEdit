"""Classify the cached max-thinking answers so the next hypothesis is chosen from evidence.

For every case in the effort cache: does the last line match the target, and what does the tail of
the reasoning look like?  A failure whose reasoning ends with the right number in prose but a wrong
final line is a *format/salience* failure (rank-one friendly).  A failure whose arithmetic is simply
wrong is a *compute* failure (not rank-one friendly).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--effort", default="xhigh")
    ap.add_argument("--tail", type=int, default=320)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    cache = server.BENCH_ROOT / "cache" / f"effort-{args.effort}"
    lines = []
    for case in suite["cases"]:
        path = cache / f"{server._bench_key(case, args.effort)}.json"
        if not path.is_file():
            lines.append(f"--- {case['id']}: NOT MEASURED")
            continue
        res = json.loads(path.read_text(encoding="utf-8"))["result"]
        content = res.get("content") or ""
        got = server._answer_line(content)
        ok = server._norm_answer(got) == server._norm_answer(case["target"])
        tail = content[-args.tail:].replace("\n", " ⏎ ")
        lines.append(f"--- {case['id']}: {'PASS' if ok else 'FAIL'} tok={(res.get('usage') or {}).get('completion_tokens')} "
                     f"got={got[:60]!r} want={case['target'][:60]!r}\n    tail: {tail}")
    text = "\n".join(lines)
    out = Path(args.out) if args.out else ROOT / "trials" / "harness" / f"tails-{args.suite}-{args.effort}.txt"
    out.write_text(text, encoding="utf-8")
    print(f"[out] {out} cases={len(suite['cases'])}")
    print(text[:1200])


if __name__ == "__main__":
    main()
