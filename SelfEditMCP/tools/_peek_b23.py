import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']
for c in cases:
    print(c['id'], repr(c['target'])[:40], len(c['input']), c.get('max_tokens'))