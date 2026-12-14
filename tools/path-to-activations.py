"""Is the pipeline end-to-end usable: chosen driver -> recorded events -> activations?"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c
import research_gate as g
from tools.mk_tokens import load_tokenizer
import paired_states as ps

tid, cid = sys.argv[1], sys.argv[2]
folder, sub = c.iteration.trial(tid)
rows = {r['case']: r for r in g.records(sub)}
row = rows[cid]
print('driver', row['driver']['id'], 'graders', [x['id'] for x in row['graders']], 'max_tokens', row['max_tokens'])
leg = g.load(folder / (cid + '.base.json'))
print('leg keys', sorted(leg.keys())[:12])
session = Path(leg['pi_session'])
print('session exists', session.is_file(), session.name[:24])
tok = load_tokenizer(Path('C:/Users/epicc/Desktop/StrataPortable/models/qwen4/pack/tokenizer'))
try:
    ids, pos = ps.branch(folder, row, tok, target_path=None)
    print('branch tokens', len(ids), 'position', pos)
except Exception as exc:
    print('branch failed:', type(exc).__name__, str(exc)[:160])