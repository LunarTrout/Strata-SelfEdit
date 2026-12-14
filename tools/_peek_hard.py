import json,pathlib
d=json.loads(pathlib.Path('bench/bbeh-hard.json').read_text(encoding='utf-8-sig'))
print(type(d).__name__, list(d.keys())[:6] if isinstance(d,dict) else len(d))
items = d['cases'] if isinstance(d,dict) and 'cases' in d else d
print('n cases',len(items)); print(json.dumps(items[0])[:500])
