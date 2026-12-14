import json, glob, re
from pathlib import Path

suites = ['bbeh-hard.json', 'bbeh23.json', 'fail3.json']
rows = []
for name in suites:
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if not isinstance(c, dict) or c.get('target') is None:
            continue
        target = str(c['target']).strip()
        # wrong answer = first other distinct short token from the same output space
        pool = re.findall(r'[A-Za-z0-9]+', target)
        wrong = 'none'
        rows.append([path.stem, c['id'], target[:24], wrong])

out = Path('tools/screen-cases.json')
out.write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
print('cases:', len(rows))
for r in rows[:15]:
    print(r)