"""Offline paired-delta table: quick_eval jobs already contain base+candidate legs on identical input.

Aggregates wins/losses/ties/both_failed per adapter over stored job results.
Usage: python tools/paired-delta-table.py [min_rows]
"""
import glob
import json
import sys


def main() -> None:
    minimum = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    stats = {}
    for path in glob.glob('trials/jobs/*.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        res = d.get('result') or {}
        adapter = res.get('adapter_id') or 'base'
        s = stats.setdefault(adapter, {"rows": 0, "wins": 0, "losses": 0, "ties": 0, "both_failed": 0})
        for row in res.get('rows', []) or []:
            verdict = row.get('verdict')
            if not verdict:
                continue
            s["rows"] += 1
            s[verdict] = s.get(verdict, 0) + 1
    out = {k: v for k, v in stats.items() if v["rows"] >= minimum}
    ranked = sorted(out.items(),
                    key=lambda kv: (kv[1].get("win", 0) - kv[1].get("loss", 0), kv[1]["rows"]),
                    reverse=True)
    print(json.dumps([{"adapter": k, **v,
                       "net": v.get("win", 0) - v.get("loss", 0)} for k, v in ranked], indent=2))


if __name__ == "__main__":
    main()