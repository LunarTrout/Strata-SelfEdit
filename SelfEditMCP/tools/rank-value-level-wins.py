import glob, json, os, re


def value_of(text):
    nums = re.findall(r'-?\d+', str(text))
    return tuple(nums[:40])


rows = []
for base in sorted(glob.glob('trials/*/*.base.json')):
    cand = base[:-len('.base.json')] + '.candidate.json'
    if not os.path.exists(cand):
        continue
    try:
        b = json.load(open(base, encoding='utf-8'))
        c = json.load(open(cand, encoding='utf-8'))
    except Exception:
        continue
    bf = (b.get('files') or {}).get('answer.json')
    cf = (c.get('files') or {}).get('answer.json')
    vb, vc = value_of(bf), value_of(cf)
    if vb and vc and vb != vc:
        rows.append((os.path.basename(os.path.dirname(base)), os.path.basename(base).replace('.base.json', ''), str(bf)[:60], str(cf)[:60]))

for tid, leg, b, c in rows[:10]:
    print(tid, leg, '|', b, '->', c)
print('value-changing pairs:', len(rows))