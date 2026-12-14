"""Difficulty band table: tokens spent vs verdict per case, across completed trials.

Purpose: pick an intermediate difficulty before interpreting weights. Cases where the
bare parent passes cheaply are useless as discriminators; cases that exhaust the budget
are unreachable. The usable band is where some runs pass and some fail inside budget.
Usage: python -X utf8 tools/band322.py [--out trials/logic-fork/band322.json]
"""
import argparse
import json
import pathlib

TRIALS = ['1849b8709b63c6245ec742d2', 'b7556a07441853f18cf60a59', 'c33404392e870af60cb79dc4',
          '3d6db0de459c73525e7900bb', '87bf30dc94fb86709ca42904', '6012c7f02f0d2cf22815a16c',
          '1b538e5f923e6ef1ec491bf2', '2c0d604a82adb9d151c5d099', 'aa28e3d985a3c25bc2b5cb80']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='trials/logic-fork/band322.json')
    args = ap.parse_args()
    rows = []
    for tid in TRIALS:
        base = pathlib.Path('trials') / tid
        res = base / 'result.json'
        if not res.is_file():
            continue
        r = json.loads(res.read_text(encoding='utf-8-sig'))
        for leg_path in sorted(base.glob('*.json')):
            if leg_path.name in ('result.json', 'state.json', 'pairs.partial.json'):
                continue
            try:
                d = json.loads(leg_path.read_text(encoding='utf-8-sig'))
            except Exception:
                continue
            u = d.get('usage') or {}
            rows.append({'trial': tid[:8], 'case': leg_path.name.split('.')[0],
                         'side': leg_path.name.split('.')[-2],
                         'tokens': u.get('completion_tokens'),
                         'reasoning': (u.get('completion_tokens_details') or {}).get('reasoning_tokens'),
                         'finish': d.get('finish'), 'steps': d.get('steps')})
    by_case = {}
    for r in rows:
        by_case.setdefault(r['case'], []).append(r)
    band = {c: {'n': len(v), 'min_tok': min(x['tokens'] or 0 for x in v),
                'max_tok': max(x['tokens'] or 0 for x in v),
                'truncated': sum(1 for x in v if x['finish'] == 'length')}
            for c, v in by_case.items()}
    out = pathlib.Path(args.out)
    out.write_text(json.dumps({'band': band, 'rows': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(band, indent=1))
    print('wrote', out)


if __name__ == '__main__':
    main()
