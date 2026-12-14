"""Find adapters with STABLE verdicts across repeats (signal above 33% noise floor)."""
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
stable_win = []
for k, v in by.items():
    if len(v) >= 2 and all(x == 'win' for x in v):
        stable_win.append((k[0], k[2], len(v)))
print('adapters with STABLE wins across repeats:', len(stable_win))
for ad, case, n in stable_win[:8]:
    print(str(ad)[:12], case, 'x', n)