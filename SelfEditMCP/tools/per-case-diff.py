"""Per-case comparison of candidate runs against the deterministic base line."""
import glob
import json

base = {}
for path in glob.glob('trials/harness/base-*.json'):
    d = json.load(open(path, encoding='utf-8-sig'))
    for r in d.get('rows', []):
        if r.get('cached'):
            base[r['id']] = (r.get('got'), r.get('ok'))

for path in sorted(glob.glob('trials/harness/cand-*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    for r in d.get('rows', []):
        b = base.get(r['id'])
        if not b:
            continue
        same = (str(b[0])[:12] == str(r.get('got'))[:12]) and (b[1] == r.get('ok'))
        print('%-46s %-22s base_ok=%-5s cand_ok=%-5s answer_match=%s' % (
            path.split('\\')[-1][:46], r['id'][:22], b[1], r.get('ok'), same))