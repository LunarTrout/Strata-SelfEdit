"""Prompt + a real continuation, so decode positions exist past the prompt."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from logic_fork import TOKENIZER, prompt
c = [x for x in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases'] if x['id'] == 'sarc_triples-0'][0]
ids = prompt(dict(input=c['input']))
cont = TOKENIZER.encode(' 1,0,1', parse_special=False)
p = ROOT / 'trials/tokens/sarc-decode.tokens'
p.write_text(','.join(map(str, ids + cont)))
print(p.name, len(ids), len(cont), 'total', len(ids) + len(cont))