"""Same two cases, wider wall so neither leg loops: base itself looped at 8192 chars."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
old = json.loads((ROOT / 'trials/manifests/logic185-plus-control.json').read_text(encoding='utf-8-sig'))
old['name'] = 'logic185-plus-control-v2'
old['note'] = old['note'] + ' v2: per-case wall raised from 8192 to 12000 tokens because the base leg itself degenerated into a repetition loop at the 8192 wall, which made that control unstable across legs.'
old['budget']['max_total_tokens'] = 40000
for c in old['groups'][0]['cases']:
    c['max_tokens'] = 12000
out = ROOT / 'trials/manifests/logic185-plus-control-v2.json'
out.write_text(json.dumps(old, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, [c['id'] for c in old['groups'][0]['cases']], old['budget'])