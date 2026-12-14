"""Diagnose whether a single neighbourhood rule can explain the training pairs of one episode."""
import json, sys
sys.path.insert(0, 'tools')
from importlib import import_module
m = import_module('episode_local_criterion') if False else None
import importlib.util
spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec); spec.loader.exec_module(elc)

d = json.load(open(sys.argv[1], encoding='utf-8-sig'))
task = json.loads(d['files']['task.json'])
trains = task['train']
per, fate, unchanged = elc.infer_offsets(trains)
for i, p in enumerate(trains):
    pred = elc.apply_rule(p['input'], per, fate, unchanged)
    diff = [(y, x, p['input'][y][x], p['output'][y][x], pred[y][x])
            for y in range(len(p['input'])) for x in range(len(p['input']))
            if pred[y][x] != p['output'][y][x]]
    print('train', i, 'marks', sorted({v for r in p['input'] for v in r if v}), 'mismatches', len(diff), diff[:6])
print('fate', {k: dict(v) for k, v in fate.items()})
print('offset votes per symbol', {s: {o: dict(c) for o, c in v.items()} for s, v in per.items()})