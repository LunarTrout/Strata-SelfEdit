"""Which cells does a failing leg get wrong, relative to the rule fitted on TRAIN only?"""
import importlib.util, json, sys

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


def main(path):
    d = json.load(open(path, encoding='utf-8-sig'))
    files = d['files']
    task = json.loads(files['task.json'])
    square = [p for p in task['train'] if len(p['input']) == len(p['input'][0])]
    per, fate, unchanged = elc.infer_offsets(square)
    test = task['test'][0]['input']
    pred = elc.apply_rule(test, per, fate, unchanged)
    got = flatten(json.loads(files['answer.json']))
    exp = [c for r in pred for c in r]
    n = len(test)
    diffs = [(y, x, test[y][x], exp[y * n + x], got[y * n + x]) for y in range(n) for x in range(n) if got[y * n + x] != exp[y * n + x]]
    print('cells differing:', len(diffs), 'of', n * n)
    for t in diffs:
        print('  (y,x)=%d,%d input=%d expected=%d written=%d' % t)


if __name__ == '__main__':
    main(sys.argv[1])