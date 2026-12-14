import json, glob, sys
want = int(sys.argv[1])
out = []
for f in glob.glob('adapters/*.json'):
    d = json.loads(open(f, encoding='utf-8-sig').read())
    c = d.get('components') or []
    if len(c) == 1 and c[0].get('layer') == want:
        out.append((__import__('pathlib').Path(f).stem, d.get('hypothesis', '')[:70]))
print('count', len(out))
for x in out[:5]:
    print(x)