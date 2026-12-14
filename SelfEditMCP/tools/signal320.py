"""Discriminating metric for verification legs (offline, no GPU).

Per leg we compute, against an external reference implementation:
  resolved   - statically resolvable gold pairs (literal board + direction compared to a literal)
  correct    - how many of those pairs are numerically right
  fail_pos   - ordinal position (1-based) of the first failing assertion when the harness runs
  verdict_ok - whether the harness passes as a whole
Usage: python -X utf8 tools/signal320.py [--out path.json]
"""
import argparse
import ast
import json
import pathlib
import subprocess
import sys
import tempfile

IDS = ['07df8b7f065f5433fbc2d041', 'a41a2d30a4d820fc35fe14a7', '88f390f0c81e344bec5891f8',
       'cea7a6de999acd96e5cc9ad0', 'de79cc9952fbb9468a9d2367', '4781d603f1e6e243dccb3e93',
       '10706d2698203148c7da09b0', '1b538e5f923e6ef1ec491bf2', '2c0d604a82adb9d151c5d099',
       'aa28e3d985a3c25bc2b5cb80']

REFERENCE = pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8') \
    .split("REFERENCE = '''")[1].split("'''")[0]


def lit(n):
    try:
        return ast.literal_eval(n)
    except Exception:
        return None


def gold_pairs(src, ns):
    ref = ns['move']
    tree = ast.parse(src)
    consts = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.List, ast.Tuple)):
            v = lit(n.value)
            for t in n.targets:
                if isinstance(t, ast.Name):
                    consts[t.id] = v
    parent = {}
    for n in ast.walk(tree):
        for ch in ast.iter_child_nodes(n):
            parent[ch] = n
    seen, resolved, correct = set(), 0, 0
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call) or getattr(n.func, 'id', None) != 'move' or len(n.args) < 2:
            continue
        b, dd = lit(n.args[0]), lit(n.args[1])
        if b is None and isinstance(n.args[0], ast.Name):
            b = consts.get(n.args[0].id)
        if dd not in ('left', 'right', 'up', 'down'):
            continue
        if not (isinstance(b, list) and len(b) == 4 and all(isinstance(r, list) and len(r) == 4 for r in b)):
            continue
        cur, exp = n, None
        while cur in parent:
            cur = parent[cur]
            if isinstance(cur, ast.Compare):
                for side in [cur.left] + list(cur.comparators):
                    v = lit(side)
                    if not isinstance(v, (list, tuple)) or not v:
                        continue
                    cand = [list(r) for r in v] if len(v) == 4 and all(
                        isinstance(r, (list, tuple)) and len(r) == 4 for r in v) else None
                    if cand is None and len(v) == 2 and isinstance(v[0], (list, tuple)) and len(v[0]) == 4:
                        cand = [list(r) for r in v[0]]
                    if cand:
                        exp = cand
                        break
                if exp:
                    break
        if exp is None:
            continue
        key = (json.dumps(b), dd, json.dumps(exp))
        if key in seen:
            continue
        seen.add(key)
        resolved += 1
        try:
            if ref([r[:] for r in b], dd)[0] == exp:
                correct += 1
        except Exception:
            pass
    return resolved, correct


def run_leg(path):
    d = json.loads(path.read_text(encoding='utf-8-sig'))
    files = d.get('files') or {}
    harness = [k for k in files if k != 'move.py']
    ns = {}
    exec(REFERENCE, ns)
    row = {'trial': path.parent.name[:8], 'leg': path.name, 'steps': d['steps'],
           'finish': d['finish'], 'tokens': d['usage']['completion_tokens'],
           'reasoning': d['usage']['completion_tokens_details']['reasoning_tokens'],
           'resolved': 0, 'correct': 0}
    last_version = None
    for m in d['trajectory']['messages']:
        if m.get('role') != 'assistant':
            continue
        c = m.get('content')
        if isinstance(c, list):
            c = ' '.join(str(x.get('text', '')) for x in c if isinstance(x, dict))
        try:
            obj = json.loads(c)
        except Exception:
            continue
        a = obj.get('args', {})
        if obj.get('tool') == 'write_file' and a.get('path') in ('check.py', 'check_move.py'):
            last_version = a.get('content', '')
    if last_version:
        try:
            row['resolved'], row['correct'] = gold_pairs(last_version, ns)
        except SyntaxError:
            row['syntax_error'] = True
    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        (tdp / 'move.py').write_text(REFERENCE, encoding='utf-8')
        for name, text in files.items():
            if name != 'move.py':
                (tdp / name).write_text(text, encoding='utf-8')
        ok = True
        for name in harness:
            r = subprocess.run([sys.executable, name], cwd=td, capture_output=True, text=True)
            if r.returncode != 0:
                ok = False
        row['harness_ok'] = ok
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='trials/logic-fork/traj320_signal_all.json')
    args = ap.parse_args()
    rows = []
    for tid in IDS:
        F = pathlib.Path('trials') / tid
        if not F.is_dir():
            continue
        for p in sorted(list(F.glob('*.base.json')) + list(F.glob('*.candidate.json'))):
            rows.append(run_leg(p))
    base = [r for r in rows if r['leg'].endswith('.base.json')]
    cand = [r for r in rows if r['leg'].endswith('.candidate.json')]

    def agg(sel):
        res = sum(r['resolved'] for r in sel)
        cor = sum(r['correct'] for r in sel)
        return {'legs': len(sel), 'harness_ok': sum(1 for r in sel if r.get('harness_ok')),
                'resolved_pairs': res, 'correct_pairs': cor,
                'gold_accuracy': round(cor / res, 3) if res else None}
    out = {'summary': {'all': agg(rows), 'base_legs': agg(base), 'candidate_legs': agg(cand)},
           'rows': rows}
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['summary'], indent=1))
    print('wrote', args.out)


if __name__ == '__main__':
    main()
