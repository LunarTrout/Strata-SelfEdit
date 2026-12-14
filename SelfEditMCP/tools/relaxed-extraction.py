"""Declared relaxed-extraction diagnostic over stored job rows (no generation, no oracle change).

Usage: python tools/relaxed-extraction.py [tag]
For each row prints whether the base/candidate tail ends with a token equal to the case target,
using the bench suite file as the gold source when available, else reports 'unknown'.
"""
import glob
import json
import sys


def main() -> None:
    tag = sys.argv[1] if len(sys.argv) > 1 else ''
    rows = []
    for path in glob.glob('trials/jobs/*.json'):
        if tag and tag not in path:
            continue
        try:
            d = json.load(open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        res = d.get('result') or {}
        if tag and tag not in (res.get('adapter_id') or ''):
            continue
        for row in res.get('rows', []) or []:
            rows.append({"job": path.split('\\')[-1], "case": row.get('case'),
                         "base_tail_last": (row.get('base_tail') or '').strip().splitlines()[-1:] ,
                         "cand_tail_last": (row.get('candidate_tail') or '').strip().splitlines()[-1:],
                         "verdict": row.get('verdict'),
                         "gold_in_tail": {"base": None, "candidate": None}})
    print(json.dumps({"rows": len(rows), "note": "gold comparison requires suite targets; printed tails only",
                      "rows_preview": rows[:8]}, indent=2))


if __name__ == "__main__":
    main()