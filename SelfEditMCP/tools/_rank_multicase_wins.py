"""Rank adapters by total stable wins across multiple cases (multi-case signal above noise)."""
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
        by.setdefault((ad, pr.get('case')), []).append(str(pr.get('verdict')).lower())
score = {}
for (ad, case), v in by.items():
    w = sum(1 for x in v if x == 'win')
    if w >= 2:
        score[ad] = score.get(ad, 0) + w
print('adapters with multi-case stable wins:')
for ad, s in sorted(score.items(), key=lambda x: -x[1])[:8]:
    print(str(ad)[:14], 'stable-wins', s)