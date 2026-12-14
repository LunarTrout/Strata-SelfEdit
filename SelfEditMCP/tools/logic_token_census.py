"""Token census of solved arms: how much budget is actually needed (no engine use)."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
from logic_score import truth

vals = []
for p in sorted(LAB.glob('*.json')):
    m = re.match(r'(?:fresh|eqbud|budget|cue-xfer|perturb)-(\d+)', p.stem)
    if not m or p.stem in ('summary', 'report'):
        continue
    i = int(m.group(1))
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    r = json.loads(p.read_text())
    if 'text' not in r:
        continue
    line = r['text'].strip().splitlines()[-1].lower()
    ok = line.removeprefix('final answer: ').rstrip('.') == tgt
    if ok and not r.get('budget_hit', len(r['tokens']) >= r['limit']):
        vals.append((p.stem, len(r['tokens'])))
vals.sort(key=lambda x: x[1])
print('solved_arms', len(vals), 'median_tokens', vals[len(vals) // 2][1] if vals else None)
print('min', vals[:3], 'max', vals[-3:])