"""Which links does 167 get right/wrong? Offline replay against the independent solution."""
import json, re, itertools
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']

s = DATA[167]['input']
eq = re.findall(r'The person at the ([a-z ]+?) (?:says the person at the ([a-z ]+?) )?(tells the truth|lies)\.', s)
nodes = sorted({n for a, b, _ in eq for n in (a, b) if n})
queries = re.findall(r'Does the person at the (.+?) tell the truth\?', s)
sols = []
for bits in itertools.product((False, True), repeat=len(nodes)):
    v = dict(zip(nodes, bits)); v[''] = True
    if all((v[a] == v[b]) == (pol == 'tells the truth') for a, b, pol in eq):
        sols.append(v)
assert len(sols) == 1, sols
sol = sols[0]
r = json.loads((LAB / 'fresh-167.json').read_text())
text = r['text']
for a, b, pol in eq:
    want = (sol[a] == sol[b]) == (pol == 'tells the truth')
    print(('OK ' if want else 'BAD'), f'{a} -> {b} [{pol}]', 'value', sol.get(b))
print('queries', queries, 'solution', [int(sol[q]) for q in queries])
mentions = re.findall(r'(?:zoo|skate park|beach)[^\n]{0,60}', text.lower())[:6]
for m in mentions:
    print('  mention:', m.strip()[:70])