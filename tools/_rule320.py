"""Which implicit merge rule does the model's hand-gold follow? (offline, independent)

Variants:
  std   - standard 2048: slide, merge equal adjacent pairs once, merged tile locked
  chain - repeat merging until no equal adjacent pair remains in the line
  pool  - merge every equal value in the line ignoring position/gaps
For each resolvable gold pair we ask which variant reproduces the expected board.
"""
import ast
import collections
import json
import pathlib

IDS = ['07df8b7f065f5433fbc2d041', 'a41a2d30a4d820fc35fe14a7', '88f390f0c81e344bec5891f8',
       'cea7a6de999acd96e5cc9ad0', 'de79cc9952fbb9468a9d2367', '4781d603f1e6e243dccb3e93',
       '10706d2698203148c7da09b0', '1b538e5f923e6ef1ec491bf2', '2c0d604a82adb9d151c5d099']


def line_std(vals):
    out, i = [], 0
    while i < len(vals):
        if i + 1 < len(vals) and vals[i] == vals[i + 1]:
            out.append(vals[i] * 2)
            i += 2
        else:
            out.append(vals[i])
            i += 1
    return out


def line_chain(vals):
    out = line_std(vals)
    changed = True
    while changed:
        changed = False
        for k in range(len(out) - 1):
            if out[k] and out[k] == out[k + 1]:
                out[k] *= 2
                del out[k + 1]
                changed = True
                break
    return out


def line_pool(vals):
    counts = collections.Counter(vals)
    out = []
    for v in sorted(counts, reverse=True):
        n = counts[v] // 2
        if n:
            out.extend([v * 2] * n)
            counts[v] -= 2 * n
        if counts[v]:
            out.append(v * counts[v])
    return out


def build(line_fn):
    def move(board, d):
        res = [[0] * 4 for _ in range(4)]
        score = 0
        for i in range(4):
            coords = [(i, j) if d in ('left', 'right') else (j, i) for j in range(4)]
            if d in ('right', 'down'):
                coords.reverse()
            vals = [board[y][x] for y, x in coords if board[y][x]]
            flat = line_fn(vals[:])
            pad = flat + [0] * (4 - len(flat))
            for k, (y, x) in enumerate(coords):
                res[y][x] = pad[k]
            score += sum(a for a, b in zip(flat, flat[1:]) if False)
        return res
    return move


def lit(n):
    try:
        return ast.literal_eval(n)
    except Exception:
        return None


def main():
    counts = collections.Counter()
    examples = []
    for tid in IDS:
        F = pathlib.Path('trials') / tid
        if not F.is_dir():
            continue
        for p in sorted(list(F.glob('*.base.json')) + list(F.glob('*.candidate.json'))):
            d = json.loads(p.read_text(encoding='utf-8-sig'))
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
                if obj.get('tool') != 'write_file' or a.get('path') not in ('check.py', 'check_move.py'):
                    continue
                src = a.get('content', '')
                try:
                    tree = ast.parse(src)
                except SyntaxError:
                    counts['syntax_error_version'] += 1
                    continue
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
                for n in ast.walk(tree):
                    if not isinstance(n, ast.Call) or getattr(n.func, 'id', None) != 'move' or len(n.args) < 2:
                        continue
                    b = lit(n.args[0])
                    dd = lit(n.args[1])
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
                                if len(v) == 4 and all(isinstance(r, (list, tuple)) and len(r) == 4 for r in v):
                                    exp = [list(r) for r in v]
                                    break
                                if len(v) == 2 and isinstance(v[0], (list, tuple)) and len(v[0]) == 4 and all(
                                        isinstance(r, (list, tuple)) and len(r) == 4 for r in v[0]):
                                    exp = [list(r) for r in v[0]]
                                    break
                            if exp:
                                break
                    if exp is None:
                        counts['unresolved'] += 1
                        continue
                    counts['resolved_pairs'] += 1
                    std = build(line_std)(b, dd)
                    chn = build(line_chain)(b, dd)
                    pool = build(line_pool)(b, dd)
                    if exp == std:
                        counts['matches_std'] += 1
                    elif exp == chn:
                        counts['matches_chain_only'] += 1
                        examples.append((tid[:8], p.name, b, dd, exp, chn))
                    elif exp == pool:
                        counts['matches_pool_only'] += 1
                        examples.append((tid[:8], p.name, b, dd, exp, pool))
                    else:
                        counts['matches_none'] += 1
                        examples.append((tid[:8], p.name, b, dd, exp, std))
    out = pathlib.Path('trials/logic-fork/traj320_rule_fit.json')
    out.write_text(json.dumps({'counts': dict(counts), 'examples': examples[:6]},
                              ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(dict(counts), indent=1))


if __name__ == '__main__':
    main()
