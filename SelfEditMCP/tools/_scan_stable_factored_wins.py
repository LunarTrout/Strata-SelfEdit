"""Find FACTORED adapters with stable wins (>=2 repeats, all win) compatible with current trunk."""
import json, glob, os
sub = {}
for p in glob.glob('trials/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if not isinstance(d, dict) or 'bundle_sha256' not in d:
        continue
    tid = os.path.basename(p)[:-5]
    sub[tid] = (d.get('adapter_id'), d.get('bundle_sha256'))
by = {}
for tid, (ad, sha) in sub.items():
    rp = f'trials/{tid}/result.json'
    if not os.path.exists(rp):
        continue
    try:
        r = json.load(open(rp))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        by.setdefault((ad, sha, pr.get('case')), []).append(str(pr.get('verdict')).lower())
factored = set()
for p in glob.glob('adapters/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if d.get('format', '').endswith('factored.v1'):
        factored.add(os.path.basename(p)[:-5])
stable = [(k[0], k[2], len(v)) for k, v in by.items() if len(v) >= 2 and all(x == 'win' for x in v)]
print('stable-win factored adapters:', sum(1 for ad, _, _ in stable if ad in factored))
for ad, case, n in stable:
    if ad in factored:
        print(str(ad)[:14], case, 'x', n)