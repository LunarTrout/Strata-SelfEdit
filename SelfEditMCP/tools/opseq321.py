"""Ordered assertion sequence of a harness, graded by an external reference (offline).

Every `assert` statement is rewritten into a logged check; the harness then runs against
the independent reference implementation of move(). The output is the ordered list of
(index, expression, outcome), so the first *invalid* operation can be read directly and
compared between a passing and a failing leg that share prefix and branch note.
Usage: python -X utf8 tools/opseq321.py <trial> <case> <base|candidate>
"""
import ast
import json
import pathlib
import sys

REF = pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8') \
    .split("REFERENCE = '''")[1].split("'''")[0]


class Log:
    def __init__(self):
        self.rows = []

    def add(self, i, expr, ok):
        self.rows.append({'i': len(self.rows)+1, 'source_assert': i, 'expr':expr[:160], 'ok':bool(ok)})
        return bool(ok)


def rewrite(src):
    tree = ast.parse(src)
    log = Log()
    counter = {'n': 0}

    class T(ast.NodeTransformer):
        def visit_Assert(self, node):
            counter['n'] += 1
            idx = counter['n']
            expr = ast.unparse(node.test)[:160]
            cond = ast.parse(f"__log.add({idx}, {expr!r}, bool({ast.unparse(node.test)}))", mode='eval').body
            raise_call = ast.parse("_OpError()", mode='eval').body
            if node.test is None:
                return node
            return ast.If(test=ast.UnaryOp(op=ast.Not(), operand=cond),
                          body=[ast.Raise(exc=raise_call)], orelse=[])
    new = T().visit(tree)
    ast.fix_missing_locations(new)
    ns = {}
    exec(REF, ns)
    ns['__log'] = log
    ns['_OpError'] = _OpError
    import types
    mod = types.ModuleType('move')
    mod.move = ns['move']
    old_move = sys.modules.get('move')
    sys.modules['move'] = mod
    code = compile(new, '<harness>', 'exec')
    try:
        exec(code, ns)
    except _OpError:
        pass
    except Exception as exc:
        log.rows.append({'i': -1, 'expr': 'runtime:' + type(exc).__name__ + ':' + str(exc)[:80], 'ok': False})
    finally:
        if old_move is None: sys.modules.pop('move',None)
        else: sys.modules['move']=old_move
    return log.rows


class _OpError(Exception):
    pass


def main():
    tid, case, side = sys.argv[1], sys.argv[2], sys.argv[3]
    d = json.loads((pathlib.Path('trials') / tid / f'{case}.{side}.json').read_text(encoding='utf-8-sig'))
    src = None
    for m in d['trajectory']['messages']:
        if m.get('role') != 'assistant':
            continue
        c = m.get('content')
        if isinstance(c, list):
            c = ' '.join(str(x.get('text', '')) for x in c if isinstance(x, dict))
        try:
            o = json.loads(c)
        except Exception:
            continue
        a = o.get('args', {})
        if o.get('tool') == 'write_file' and a.get('path') in ('check.py', 'check_move.py'):
            src = a['content']
            break
    if not src: raise ValueError('No initial check script, no usable label')
    rows = rewrite(src)
    if not rows: raise ValueError('No assertions observed, no usable label')
    bad = next((r for r in rows if not r['ok']), None)
    print(json.dumps({'trial': tid[:8], 'case': case, 'side': side,
                      'tokens': d['usage']['completion_tokens'], 'checks': len(rows),
                      'first_invalid_index': (bad or {}).get('i'),
                      'first_invalid_expr': (bad or {}).get('expr'),
                      'invalid_count': sum(1 for r in rows if not r['ok'])}, indent=1))


if __name__ == '__main__':
    main()
