"""Token files for case 17: failing bare arm vs succeeding chain arm (common prefix 351)."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
OUT = Path(__file__).resolve().parents[1] / 'trials' / 'tokens'
a = json.loads((LAB / 'slice-17-bare.json').read_text())
b = json.loads((LAB / 'ledger-17.json').read_text())
ta = a['input'] + a['tokens']
tb = b['input'] + b['tokens']
(OUT / 'pair17-fail.tokens').write_text(','.join(map(str, ta)))
(OUT / 'pair17-success.tokens').write_text(','.join(map(str, tb)))
print('fail', len(ta), 'success', len(tb))