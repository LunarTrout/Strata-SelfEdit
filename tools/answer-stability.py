"""Measure answer-level stability across repeated fast-loop runs (no generation).

Usage: python tools/answer-stability.py <tag-glob> [case-id]
Groups rows by case id across trials/harness/*-<tag>.json and reports the number of
distinct answers, exact-match rate against target, and token spread.
"""
import glob
import json
import re
import sys
from collections import defaultdict


def main() -> None:
    pattern = sys.argv[1] if len(sys.argv) > 1 else '*'
    want_case = sys.argv[2] if len(sys.argv) > 2 else None
    rows = defaultdict(list)
    for path in glob.glob('trials/harness/*.json'):
        m = re.search(r'-(.+)\.json$', path.split('\\')[-1])
        tag = m.group(1) if m else path
        if pattern != '*' and pattern not in tag:
            continue
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        for r in d.get('rows', []) or []:
            cid = r.get('id')
            if want_case and cid != want_case:
                continue
            rows[cid].append((tag, r.get('got'), r.get('target'), r.get('tokens'), r.get('ok')))
    out = {}
    for cid, entries in sorted(rows.items()):
        answers = {e[1] for e in entries}
        oks = {bool(e[4]) for e in entries}
        toks = [e[3] for e in entries if isinstance(e[3], int)]
        target = next((e[2] for e in entries if e[2]), None)
        out[cid] = {"runs": len(entries), "distinct_answers": len(answers),
                    "exact_match": sum(1 for e in entries if e[1] == target),
                    "verdict_stable": len(oks) == 1,
                    "token_min": min(toks) if toks else None,
                    "token_max": max(toks) if toks else None}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()