"""Pre-run screen verdict: candidate vs base exact-match counts over >=2 repeats per side.

Usage: python tools/screen-verdict.py <candidate_tag> <base_tag> [case-id ...]
Reads trials/harness/cand-*-<tag>.json and base-*-<tag>.json, counts exact matches and
verdict stability, and emits REJECT/PASS. Rule (lessons 98, 105, 107): a claim requires
candidate exact_match strictly greater than base on the same cases, with >=2 runs each.
"""
import glob
import json
import re
import sys
from collections import defaultdict


def load(tag: str, prefix: str):
    rows = []
    for path in glob.glob('trials/harness/*.json'):
        name = path.split('\\')[-1]
        if not name.startswith(prefix) or not name.endswith('-' + tag + '.json'):
            continue
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        rows.extend(d.get('rows', []) or [])
    return rows


def summarize(rows, want):
    by_case = defaultdict(list)
    for r in rows:
        cid = r.get('id')
        if want and cid not in want:
            continue
        by_case[cid].append((r.get('got'), r.get('target'), r.get('ok')))
    out = {}
    for cid, entries in by_case.items():
        target = next((e[1] for e in entries if e[1]), None)
        out[cid] = {"runs": len(entries),
                    "exact": sum(1 for e in entries if e[0] == target),
                    "stable": len({bool(e[2]) for e in entries}) == 1}
    return out


def main() -> None:
    cand_tag, base_tag = sys.argv[1], sys.argv[2]
    want = set(sys.argv[3:]) or None
    cand = summarize(load(cand_tag, 'cand'), want)
    base = summarize(load(base_tag, 'base'), want)
    shared = sorted(set(cand) & set(base))
    gain = {c: (cand[c]["exact"] - base[c]["exact"]) for c in shared}
    enough = all(cand[c]["runs"] >= 2 and base[c]["runs"] >= 2 for c in shared) if shared else False
    verdict = ("REJECT_insufficient_runs" if not enough else
               "PASS" if any(v > 0 for v in gain.values()) else "REJECT_no_gain")
    print(json.dumps({"shared_cases": shared, "candidate": cand, "base": base,
                      "gain_per_case": gain, "verdict": verdict}, indent=2))


if __name__ == "__main__":
    main()