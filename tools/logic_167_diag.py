"""Localize the genuine failure of case 167 (no labels fed back to the model)."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth

r = json.loads((LAB / 'fresh-167.json').read_text())
tgt = truth(DATA[167]['input'])
st, pos, q = lc.inspect_chain(DATA[167]['input'], r['text'])
print('status', st, 'char', pos, 'quote', q)
print('target', tgt)
print('tail', ascii(r['text'][-120:]))
lines = [l for l in r['text'].splitlines() if '=' in l or ':' in l]
for l in lines[:8]:
    print('  ', l.strip()[:90])