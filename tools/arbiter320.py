"""External arbiter for verification harnesses (offline, no GPU, no model gold).

For every leg artifact of the TRAJ-320 window we replace the model's move.py with an
independent reference implementation written here, then execute the leg's own harness.
Two independent readings follow:
  * harness_gold_ok  -> the expectations the model wrote are numerically correct
  * code_agreement   -> the model's own move.py matches the external reference on the
                        boards its harness exercises (measured separately)
Usage: python -X utf8 tools/arbiter320.py [--ids id1,id2,...] [--out path.json]
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

IDS = ['07df8b7f065f5433fbc2d041', 'a41a2d30a4d820fc35fe14a7', '88f390f0c81e344bec5891f8',
       'cea7a6de999acd96e5cc9ad0', 'de79cc9952fbb9468a9d2367', '4781d603f1e6e243dccb3e93',
       '10706d2698203148c7da09b0', '1b538e5f923e6ef1ec491bf2', '2c0d604a82adb9d151c5d099']

REFERENCE = '''def move(board, direction):
    res = [[0] * 4 for _ in range(4)]
    score = 0
    for i in range(4):
        coords = [(i, j) if direction in ('left', 'right') else (j, i) for j in range(4)]
        if direction in ('right', 'down'):
            coords.reverse()
        vals = [board[y][x] for y, x in coords if board[y][x]]
        out, k = [], 0
        while k < len(vals):
            if k + 1 < len(vals) and vals[k] == vals[k + 1]:
                out.append(vals[k] * 2)
                score += vals[k] * 2
                k += 2
            else:
                out.append(vals[k])
                k += 1
        pad = out + [0] * (4 - len(out))
        for j, (y, x) in enumerate(coords):
            res[y][x] = pad[j]
    return res, score
'''


def run_leg(leg_path: pathlib.Path) -> dict:
    d = json.loads(leg_path.read_text(encoding='utf-8-sig'))
    files = d.get('files') or {}
    harness = [k for k in files if k != 'move.py']
    row = {'trial': leg_path.parent.name[:8], 'leg': leg_path.name, 'steps': d['steps'],
           'finish': d['finish'], 'tokens': d['usage']['completion_tokens'],
           'harness': harness, 'gold_ok_with_reference': None, 'model_code_agrees': None}
    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        (tdp / 'move.py').write_text(REFERENCE, encoding='utf-8')
        for name, text in files.items():
            if name != 'move.py':
                (tdp / name).write_text(text, encoding='utf-8')
        exits = []
        for name in harness:
            r = subprocess.run([sys.executable, name], cwd=td, capture_output=True, text=True)
            exits.append({'file': name, 'exit': r.returncode})
        row['harness_runs'] = exits
        row['gold_ok_with_reference'] = bool(exits) and all(e['exit'] == 0 for e in exits)
        # model code agreement on a fixed battery, using the leg's own move.py when present
        mv = files.get('move.py')
        if mv:
            boards = [[[2, 2, 4, 4], [0, 2, 0, 2], [4, 4, 8, 0], [2, 0, 2, 0]],
                      [[2, 2, 2, 2], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
                      [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]]
            probe = ("import json\nfrom move import move\nboards = " + json.dumps(boards) + "\n"
                     "out = []\nfor b in boards:\n"
                     "    for d in ('left', 'right', 'up', 'down'):\n"
                     "        out.append(move([r[:] for r in b], d)[0])\nprint(json.dumps(out))\n")
            with tempfile.TemporaryDirectory() as td2:
                tdp2 = pathlib.Path(td2)
                (tdp2 / 'move.py').write_text(mv, encoding='utf-8')
                r = subprocess.run([sys.executable, '-c', probe], cwd=td2, capture_output=True, text=True)
                if r.returncode == 0:
                    got = json.loads(r.stdout.strip().splitlines()[-1])
                    scope = {}
                    exec(REFERENCE, scope)
                    want = []
                    for b in boards:
                        for d in ('left', 'right', 'up', 'down'):
                            want.append(scope['move']([r[:] for r in b], d)[0])
                    row['model_code_agrees'] = got == want
                else:
                    row['model_code_agrees'] = False
    return row


def boards_fix():
    return [[[2, 2, 4, 4], [0, 2, 0, 2], [4, 4, 8, 0], [2, 0, 2, 0]],
            [[2, 2, 2, 2], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
            [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='')
    ap.add_argument('--out', default='trials/logic-fork/traj320_arbiter_report.json')
    args = ap.parse_args()
    ids = [x for x in args.ids.split(',') if x] or IDS
    rows = []
    for tid in ids:
        F = pathlib.Path('trials') / tid
        if not F.is_dir():
            continue
        for p in sorted(list(F.glob('*.base.json')) + list(F.glob('*.candidate.json'))):
            rows.append(run_leg(p))
    ok = sum(1 for r in rows if r['gold_ok_with_reference'])
    agree = sum(1 for r in rows if r['model_code_agrees'])
    summary = {'legs': len(rows), 'harness_gold_ok': ok, 'model_code_agrees': agree}
    out = pathlib.Path(args.out)
    out.write_text(json.dumps({'summary': summary, 'rows': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summary, indent=1))
    print('wrote', out)


if __name__ == '__main__':
    main()
