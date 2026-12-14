"""Quantify verdict flip-rate: same (adapter,bundle,case) across trials, count disagreeing verdicts."""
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
multi = {k: v for k, v in by.items() if len(v) > 1}
disagree = sum(1 for v in multi.values() if len(set(v)) > 1)
print('repeated (adapter,bundle,case):', len(multi), 'disagreeing:', disagree,
      'flip-rate:', round(disagree / max(len(multi), 1), 3))