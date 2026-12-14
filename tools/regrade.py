"""Re-grade every stored run with the fixed `_norm_answer` and report the flips.

`_norm_answer` stripped `" .,!?:;\"'`*_()[]{}` but not `<`/`>`, so BBEH web_of_lies-1 graded a
correct run ('<no, yes, no>' against target 'no, yes, no') as a failure.  EVALUATION.md says to fix
the test rather than blame the model, so this walks every artifact that carries a stored answer and
prints which verdicts change.  Read-only: it never rewrites a result file.

Usage: python tools/regrade.py
"""
import glob
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import server  # noqa: E402

OLD_STRIP = " .,!?:;\"'`*_()[]{}"
NEW_STRIP = " .,!?:;\"'`*_()[]{}<>"


def norm(text, strip):
    return re.sub(r"\s+", " ", str(text)).strip().casefold().strip(strip)


def answer_line(text):
    """Last line with the model's wrapper removed ('Final answer: X', '**X**')."""
    lines = [line for line in str(text or "").strip().splitlines() if line.strip()]
    line = lines[-1].strip() if lines else ""
    line = re.sub(r"(?i)^\W*final\s*answer\s*[:：]\s*", "", line)
    line = re.sub(r"(?i)^\W*answer\s*[:：]\s*", "", line)
    return line.strip().strip("*_`").strip()


def main():
    flips = []

    # 1) base legs in quick_eval's cache, for every suite that carries a target
    for suite_path in sorted((ROOT / "bench").glob("*.json")):
        data = json.loads(suite_path.read_text(encoding="utf-8"))
        cases = data if isinstance(data, list) else (data.get("cases") or [])
        for case in cases:
            target = case.get("target")
            if target is None:
                continue
            for effort in (None, "xhigh"):
                key = server._bench_key(case, effort)
                cache_dir = (server.BENCH_ROOT / "cache" if not effort
                             else server.BENCH_ROOT / "cache" / f"effort-{effort}")
                path = cache_dir / (key + ".json")
                if not path.is_file():
                    continue
                result = json.loads(path.read_text(encoding="utf-8"))["result"]
                got = answer_line(result.get("content") or "")
                old = norm(got, OLD_STRIP) == norm(target, OLD_STRIP)
                new = norm(got, NEW_STRIP) == norm(target, NEW_STRIP)
                if old != new:
                    flips.append((f"cache/{suite_path.stem}/{effort or 'legacy'}", case["id"], old, new, got[:44]))

    # 2) every cand_measure / baseline_suite result that stores the raw answer
    for path in sorted(glob.glob(str(ROOT / "trials" / "harness" / "*.json"))):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        rows = data if isinstance(data, list) else (data.get("rows") or [])
        for row in rows:
            got = str(row.get("got") or "")
            target = str(row.get("target") or "")
            if not got and not target:
                continue
            old = norm(got, OLD_STRIP) == norm(target, OLD_STRIP)
            new = norm(got, NEW_STRIP) == norm(target, NEW_STRIP)
            if old != new:
                flips.append((os.path.basename(path), row.get("id"), old, new, got[:44]))

    print(f"--- verdict flips under the fixed _norm_answer: {len(flips)} ---")
    for where, cid, old, new, got in flips:
        print(f"  {where:44s} {str(cid):24s} old={old} new={new}  got={got!r}")
    if not flips:
        print("  none")
    return 0


if __name__ == "__main__":
    sys.exit(main())