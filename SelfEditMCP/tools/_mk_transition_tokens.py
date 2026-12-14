"""Tokenize replay resume_messages (system+user+assistant turns) into capture_decode token ids."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from mk_tokens import TEMPLATE, load_tokenizer

d = json.load(open(ROOT / 'trials/manifests/replay-1fce5d497438c2e05ef53644.json'))
c = [x for g in d['groups'] for x in g['cases'] if x['id'] == 'transition-a'][0]
rm = c['input']['resume_messages']
tok = load_tokenizer()
# concatenate message contents directly (workspace resume context); content may be str or list of blocks
ids = []
for m in rm:
    content = m.get('content', '')
    if isinstance(content, list):
        content = ' '.join(b.get('text', '') for b in content if isinstance(b, dict) and b.get('text'))
    if not content:
        continue
    ids.extend(tok.encode(content, parse_special=True))
out = ROOT / 'trials/tokens/g-transition-a.tokens'
out.write_text(" ".join(str(i) for i in ids), encoding='utf-8')
print('messages', len(rm), 'tokens', len(ids), 'out', out.name)