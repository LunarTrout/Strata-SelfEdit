"""Where does 182 break: choosing the operation, or executing it? No labels supplied to the model."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
import json as _j
DATA = _j.loads((LAB / 'official.json').read_text())['examples']
from logic_slice import sources
import logic_checkpoint as lc

rec = json.loads((LAB / 'ledger-182.json').read_text())
text = rec['text']
status, pos, quote = lc.inspect_chain(DATA[182]['input'], text)
print('ledger status', status, 'at char', pos)
# per-link replay of the model's own arithmetic
lines = text.splitlines()
for ln in lines:
    if '=' in ln:
        print('  ', ln.strip()[:100])
rep = json.loads((LAB / 'repair-182.json').read_text())
s2, p2, q2 = lc.inspect_chain(DATA[182]['input'], rep['text'])
print('repair status', s2, 'first bad quote', q2)
srcs = sources(DATA[182]['input'])
print('gold chain source order:', [q[:70] for q in srcs])