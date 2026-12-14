"""Does the correct triple appear in the body while the last line disagrees? CPU-only audit."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
from logic_score import truth

files = sorted(LAB.glob('fresh-*.json')) + sorted(LAB.glob('eqbud-*-bare.json')) + sorted(LAB.glob('budget-*.json'))
rows = []
for p in files:
    m = re.match(r'(?:fresh|budget)-(\d+)(?:-\d+)?$', p.stem) or re.match(r'eqbud-(\d+)-bare', p.stem)
    if not m:
        continue
    i = int(m.group(1))
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    r = json.loads(p.read_text())
    body = r['text'].splitlines()[-1].lower()
    body_before = ' '.join(r['text'].splitlines()[:-1]).lower()
    triple = re.findall(r'\b(yes|no), (yes|no), (yes|no)\b', body_before)
    agree = bool(triple) and triple[-1] == tuple(tgt.split(', '))
    rows.append((p.stem, tuple(tgt.split(', ')), agree, bool(re.search(re.escape(tgt), body))))
for stem, tgt, agree, last_ok in rows:
    print(stem, tgt, 'body_agrees', agree, 'last_matches', last_ok)
print('cases', len(rows), 'body_agrees', sum(r[2] for r in rows), 'last_matches', sum(r[3] for r in rows))