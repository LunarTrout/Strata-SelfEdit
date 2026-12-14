import glob, json

n = t = a = 0
examples = []
for f in glob.glob('trials/*/*.json'):
    if f.endswith('result.json'):
        continue
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    n += 1
    fl = d.get('files') or {}
    if 'task.json' in fl:
        t += 1
    if fl.get('answer.json'):
        a += 1
        if len(examples) < 5:
            examples.append((f, list(fl.keys())))
print('legs', n, 'with_task', t, 'with_answer', a)
for e in examples:
    print(e)