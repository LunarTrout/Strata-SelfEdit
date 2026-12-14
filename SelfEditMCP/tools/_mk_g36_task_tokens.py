"""Tokenize the 2048 workspace task prompt (input.task) for capture_decode contrasts."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from mk_tokens import TEMPLATE, load_tokenizer
from serve.frontend import ChatTemplate

d = json.load(open(ROOT / 'trials/manifests/2048-move-workspace-fresh.json'))
case = d['groups'][0]['cases'][0]
task = case['input']['task']
rendered = ChatTemplate(TEMPLATE).render([{"role": "user", "content": task}], None, True)
ids = load_tokenizer().encode(rendered, parse_special=True)
out = ROOT / 'trials/tokens/g36-task.tokens'
out.write_text(" ".join(str(i) for i in ids), encoding='utf-8')
print('tokens', len(ids), 'out', out.name)