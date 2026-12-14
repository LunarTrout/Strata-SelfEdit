"""For each case, common token prefix between the failing bare arm and the succeeding chain arm."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
pairs = [(0, 'ledger-0'), (17, 'ledger-17'), (50, 'ledger-50'), (120, 'ledger-120'), (144, 'ledger-144')]
for i, tag in pairs:
    bare = LAB / f'slice-{i}-bare.json'
    if not bare.exists():
        print(i, 'no bare arm'); continue
    a = json.loads(bare.read_text())['input'] + json.loads(bare.read_text())['tokens']
    b = json.loads((LAB / f'{tag}.json').read_text())
    bt = b['input'] + b['tokens']
    c = 0
    for x, y in zip(a, bt):
        if x != y: break
        c += 1
    print(i, 'common', c, 'len_a', len(a), 'len_b', len(bt))