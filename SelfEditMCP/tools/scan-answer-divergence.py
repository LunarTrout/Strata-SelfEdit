"""Global scan of archived workspace legs: same task seen repeatedly, answers compared raw vs normalised."""
import glob, json
from collections import defaultdict


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


groups = defaultdict(list)
for f in glob.glob('trials/*/*.json'):
    if f.endswith('result.json'):
        continue
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    fl = d.get('files') or {}
    if 'task.json' not in fl or not fl.get('answer.json'):
        continue
    key = (len(fl['task.json']), hash(fl['task.json']))
    groups[key].append((f, fl['answer.json']))

raw_diff = norm_diff = 0
examples = []
for key, legs in groups.items():
    raw = {a for _, a in legs}
    norm = set()
    for a in raw:
        try:
            norm.add(tuple(flatten(json.loads(a))))
        except Exception:
            norm.add(a.strip())
    if len(raw) >= 2:
        raw_diff += 1
        if len(norm) >= 2:
            norm_diff += 1
            if len(examples) < 6:
                examples.append((legs[0][0], len(raw), len(norm), [a[:60] for _, a in legs[:3]]))
print('task groups', len(groups), 'raw-distinct', raw_diff, 'substantive-distinct', norm_diff)
for e in examples:
    print(e)