import glob, os, json, collections

dirs = [d for d in glob.glob('trials/projection/*') if os.path.isdir(d)]
kinds = collections.Counter()
with_verdict = []
for d in dirs:
    files = sorted(os.listdir(d))
    sub = os.path.join(d, 'output')
    subfiles = sorted(os.listdir(sub)) if os.path.isdir(sub) else []
    kinds[(len(files), tuple(f for f in subfiles if f.endswith('.f32'))[:4])] += 1
    rj = os.path.join(d, 'result.json')
    if os.path.exists(rj):
        try:
            j = json.load(open(rj, encoding='utf-8'))
            with_verdict.append((d, list(j.keys())[:8]))
        except Exception:
            pass
for k, v in kinds.most_common(6):
    print(v, k)
print('dirs with result.json:', len(with_verdict))
for d, keys in with_verdict[:5]:
    print(os.path.basename(d)[:12], keys)