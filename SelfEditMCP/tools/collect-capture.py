"""Collect pre-action captures for a trial that the standard gate accepts (fit_ready + step)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c
import decision_audit as da
import evolution as e
import paired_states as ps

tid = sys.argv[1]
mine = c.mine(tid)
diag = da.inspect(tid)
print('fit_ready', mine['fit_ready'], 'step', bool(diag.get('step')), 'mode', diag.get('mode'))
if mine['fit_ready'] and diag.get('step'):
    leader = e.g.load(ROOT / 'leader.json')
    setup = leader['adapter_id'] or '032c1194f04bd8133ef6f31c'
    tok_dir = str(ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer')
    out = ps.collect(tid, setup, tok_dir)
    print('collected', out)
else:
    print('gate refused: not collectable on this trial')