"""Does bare spontaneously produce short structured chains? Census over stored arms (CPU)."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
from logic_score import truth

short_correct = short_total = 0
for p in sorted(LAB.glob('*.json')):
    if p.stem in ('summary', 'report', 'measurements'):
        continue
    m = re.match(r'(?:fresh|eqbud|budget|cue-xfer|perturb|concise)-(\d+)', p.stem)
    if not m:
        continue
    i = int(m.group(1))
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    r = json.loads(p.read_text())
    if 'text' not in r or len(r['tokens']) > 70:
        continue
    short_total += 1
    line = r['text'].strip().splitlines()[-1].lower()
    ok = line.removeprefix('final answer: ').rstrip('.') == tgt
    short_correct += int(ok)
    print(p.stem, len(r['tokens']), ok)
print('short_arms', short_total, 'correct', short_correct)