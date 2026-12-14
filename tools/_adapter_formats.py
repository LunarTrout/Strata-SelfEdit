import json, glob, os
D = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\adapters'
fmts = {}
for f in glob.glob(os.path.join(D, '*.json')):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    fmt = d.get('format', '?')
    fmts.setdefault(fmt, []).append(os.path.basename(f))
for k, v in fmts.items():
    print(k, len(v), v[0])
# show one factored adapter keys
for f in glob.glob(os.path.join(D, '64944e48*.json')):
    d = json.load(open(f, encoding='utf-8-sig'))
    print('64944e48:', {k: str(v)[:80] for k, v in d.items()})