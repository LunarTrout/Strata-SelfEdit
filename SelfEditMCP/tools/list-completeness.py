"""Per-case criterion for list tasks: missing vs extra elements against the verbatim target."""
import glob
import json
import re

for path in sorted(glob.glob('trials/harness/*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    items = d if isinstance(d, list) else d.get('rows', [])
    for r in items:
        if not isinstance(r, dict) or 'id' not in r:
            continue
        if 'word_sorting' not in r['id']:
            continue
        target = set(x.strip() for x in re.split(r',\s*', r['target']))
        got = set(x.strip() for x in re.split(r',\s*', str(r.get('got') or '')))
        if not target:
            continue
        print('%-46s %-14s missing=%d extra=%d ok=%s' % (
            path.split('\\')[-1][:46], r['id'], len(target - got), len(got - target), r.get('ok')))