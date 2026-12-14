"""Write token files for the 182 fork: success rep vs failing rep on identical prompt."""
import json
from pathlib import Path
lab = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
out = Path(__file__).resolve().parents[1] / 'trials' / 'tokens'
rec = json.loads((lab / 'ledger-182.json').read_text())
for tag, name in (('opchoice-rep0-opname', 'l182-success'), ('opchoice-rep1-opname', 'l182-fail')):
    toks = rec['input'] + json.loads((lab / f'{tag}.json').read_text())['tokens']
    (out / f'{name}.tokens').write_text(','.join(map(str, toks)))
    print(name, len(toks))