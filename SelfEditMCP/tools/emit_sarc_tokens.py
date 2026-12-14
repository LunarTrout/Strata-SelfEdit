"""Tokens for sarc_triples-0 exactly as the harness prompt renders it (for repeated margin probes)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / 'tools'))
from logic_fork import prompt
c = [x for x in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases'] if x['id'] == 'sarc_triples-0'][0]
ids = prompt(dict(input=c['input']))
p = ROOT / 'trials/tokens/sarc-triples-0.tokens'
p.write_text(','.join(map(str, ids)))
print(p, len(ids), c['target'])