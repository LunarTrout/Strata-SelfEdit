import glob, json, os, re

rows = []
for base in sorted(glob.glob('trials/*/*.base.json')):
    cand = base[:-len('.base.json')] + '.candidate.json'
    if not os.path.exists(cand):
        continue
    b = json.load(open(base, encoding='utf-8'))
    c = json.load(open(cand, encoding='utf-8'))
    vb = [int(x) for x in re.findall(r'-?\d+', str((b.get('files') or {}).get('answer.json', '')))]
    vc = [int(x) for x in re.findall(r'-?\d+', str((c.get('files') or {}).get('answer.json', '')))]
    if not vb or not vc or vb == vc:
        continue
    rows.append((os.path.basename(os.path.dirname(base)), len(vb), len(vc)))

for tid, nb, nc in rows[:12]:
    print(tid, 'cells base', nb, 'candidate', nc)
print('pairs compared:', len(rows))