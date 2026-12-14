"""Token files for all 182 cue variants (prompt identical up to 549; divergence after the cue)."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
OUT = Path(__file__).resolve().parents[1] / 'trials' / 'tokens'
rec = json.loads((LAB / 'ledger-182.json').read_text())
for tag in ('perturb-182-v0', 'perturb-182-v1', 'perturb-182-v2', 'perturb-182-v3', 'perturb-182-v4'):
    toks = rec['input'] + json.loads((LAB / f'{tag}.json').read_text())['tokens']
    (OUT / f'{tag.replace("perturb-182-", "p182-")}.tokens').write_text(','.join(map(str, toks)))
    print(tag, len(toks))