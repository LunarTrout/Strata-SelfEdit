import json, glob, os

for tid in ('54789fe35b29fd45ef61d037', 'c5f3f78eb0d08efb2c621795'):
    for p in sorted(glob.glob('trials/%s/*base*.json' % tid)):
        d = json.load(open(p, encoding='utf-8'))
        print(tid[:8], os.path.basename(p), 'verdict=%s' % d.get('verdict'), 'finish=%s' % d.get('finish'),
              'trunc=%s' % d.get('truncated'), 'wall=%s' % d.get('budget_wall'), 'adapter_ok=%s' % d.get('adapter_ok'),
              'exh=%s' % d.get('contract_budget_exhausted'))