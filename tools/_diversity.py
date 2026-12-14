import collections,json,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/siblings.json').read_text(encoding='utf-8-sig'))
bytask=collections.defaultdict(lambda: collections.defaultdict(set))
for c in s['contrasts']:
    for side in ('yes','no'):
        for x in (c.get(side) or []):
            src=(x.get('source') or {}); t=src.get('id'); sha=x.get('input_sha')
            if t and sha: bytask[t][side].add(sha[:12])
rows=[]
for t,d in bytask.items():
    both=d['yes']&d['no']; only_p=d['yes']-d['no']; only_f=d['no']-d['yes']
    rows.append({'task':t,'pass_inputs':len(d['yes']),'fail_inputs':len(d['no']),'shared':len(both),'clean_pass':len(only_p),'clean_fail':len(only_f)})
rows.sort(key=lambda r:-min(r['clean_pass'],r['clean_fail']))
print('tasks with clean (non-shared) inputs on both sides:',sum(1 for r in rows if r['clean_pass'] and r['clean_fail']))
for r in rows[:8]: print(r)
pathlib.Path('trials/logic-fork/input_diversity.json').write_text(json.dumps(rows,indent=1),encoding='utf-8')
