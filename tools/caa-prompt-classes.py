"""Select verbatim official prompts split by measured base verdict, for CAA classes."""
import glob
import json

verdict = {}
for path in sorted(glob.glob('trials/jobs/*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    for row in (d.get('result') or {}).get('rows', []):
        case = row['case']
        if row.get('base_passed'):
            verdict.setdefault(case, []).append(True)
        else:
            verdict.setdefault(case, []).append(False)

cases = []
for f in sorted(glob.glob('bench/*.json')):
    d = json.load(open(f, encoding='utf-8-sig'))
    if isinstance(d, list):
        cs = d
    elif 'cases' in d:
        cs = d['cases']
    else:
        cs = [c for g in d.get('groups', []) for c in g['cases']]
    cases.extend(cs)

out = {'positive': [], 'negative': []}
for c in cases:
    hist = verdict.get(c['id'])
    if not hist or len(set(hist)) != 1:
        continue
    text = (c['input'].get('prompt') if isinstance(c['input'], dict) else c['input']) or c.get('task')
    prompt = str(text)[:300]
    key = 'positive' if hist[0] else 'negative'
    out[key].append({'case': c['id'], 'prompt': prompt, 'runs': len(hist)})

print(json.dumps({k: [(x['case'], x['runs']) for x in v] for k, v in out.items()}, indent=2))
json.dump(out, open('trials/evolution/caa-classes.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)