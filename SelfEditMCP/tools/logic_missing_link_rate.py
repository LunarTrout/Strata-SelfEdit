"""Rate of the 'dropped base link' signature across stored arms (CPU only)."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth

OK = [i for i, d in enumerate(DATA) if _ok(d)] if False else None
def solvable(i):
    try:
        truth(DATA[i]['input'])
        return True
    except AssertionError:
        return False

counts = {'complete': 0, 'missing': 0, 'inconsistent': 0, 'format': 0, 'unsupported': 0, 'err': 0}
cases = {}
for p in sorted(LAB.glob('*.json')):
    if p.stem in ('summary', 'report', 'opchoice-reps'):
        continue
    m = re.match(r'(.+)-(\d+)$', p.stem)
    if not m:
        continue
    i = int(m.group(2))
    if not solvable(i):
        continue
    r = json.loads(p.read_text())
    text = r.get('text', '')
    try:
        st = lc.inspect_chain(DATA[i]['input'], text)[0]
    except Exception:
        st = 'err'
    counts[st] = counts.get(st, 0) + 1
    cases.setdefault(st, []).append(p.stem)
print('counts', counts)
for k in ('missing', 'inconsistent'):
    print(k, cases.get(k, [])[:10])