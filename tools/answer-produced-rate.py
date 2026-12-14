"""Offline metric: how often does a leg actually emit a final answer (relaxed extraction)?

A tail counts as 'answered' when its last non-empty line is short (< 60 chars) and not a
markdown bullet/list fragment. Aggregated per adapter over stored job results.
Usage: python tools/answer-produced-rate.py
"""
import glob
import json


def answered(tail: str) -> bool:
    lines = [l.strip() for l in (tail or '').splitlines() if l.strip()]
    if not lines:
        return False
    last = lines[-1]
    return len(last) < 60 and not last.startswith(('*', '-', '#', '|'))


def main() -> None:
    stats = {}
    for path in glob.glob('trials/jobs/*.json'):
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        res = d.get('result') or {}
        adapter = res.get('adapter_id') or 'base'
        for row in res.get('rows', []) or []:
            s = stats.setdefault(adapter, {"rows": 0, "base_answered": 0, "cand_answered": 0})
            s["rows"] += 1
            s["base_answered"] += int(answered(row.get('base_tail')))
            s["cand_answered"] += int(answered(row.get('candidate_tail')))
    out = {k: {"rows": v["rows"],
               "base_rate": round(v["base_answered"] / v["rows"], 3),
               "cand_rate": round(v["cand_answered"] / v["rows"], 3)}
           for k, v in stats.items()}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()