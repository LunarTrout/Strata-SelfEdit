"""Check paired-trial verdict determinism: same bundle, same adapter, repeated trials."""
import json, glob, os
# group trials by bundle_sha + adapter, look for repeated identical submissions with different verdicts
by = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    s = r.get('summary') or {}
    ad = s.get('adapter')
    sha = (r.get('contract') or {}).get('bundle_sha256') if isinstance(r.get('contract'), dict) else None
    key = (ad, sha)
    by.setdefault(key, []).append((os.path.basename(os.path.dirname(str(p)))[:8], s.get('wins'), s.get('losses'), s.get('both_failed')))
reps = {k: v for k, v in by.items() if len(v) > 1 and k[0]}
print('repeated (adapter,bundle) keys:', len(reps))
for k, v in list(reps.items())[:6]:
    print(k[0][:10], (k[1] or '?')[:8], v[:4])