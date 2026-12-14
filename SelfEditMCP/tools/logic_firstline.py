"""Is the 182 failure mode (dropped first source line) systematic? CPU only, uses stored text."""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc

for i in [0, 7, 17, 19, 23, 50, 83, 120, 144, 182]:
    rec = json.loads((LAB / f'ledger-{i}.json').read_text())
    srcs = lc.sources(DATA[i]['input']) if 'input' in rec else None
    st, pos, q = lc.inspect_chain(DATA[i]['input'], rec['text'])
    first_is_direct = bool(re.match(r'The person at the .+? lies\.|tells the truth\.', srcs[0])) if srcs else None
    print(i, st, repr(q[:45]) if q else None, 'first_direct', first_is_direct)