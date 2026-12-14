import json, glob
p = glob.glob('trials/*/result.json')[5]
r = json.load(open(p))
print('top keys', list(r.keys()))
c = r.get('contract')
print('contract type', type(c).__name__, 'keys' if isinstance(c, dict) else '', list(c.keys())[:10] if isinstance(c, dict) else str(c)[:80])
s = r.get('summary') or {}
print('summary adapter', s.get('adapter'), 'bundle-ish keys', [k for k in s if 'sha' in k.lower() or 'bundle' in k.lower()])