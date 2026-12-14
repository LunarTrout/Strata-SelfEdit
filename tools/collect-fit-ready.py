"""Collect captures for every archived trial that the standard gate already accepts."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c
import decision_audit as da
import evolution as e
import paired_states as ps

runtime = sys.argv[1]
leader = e.g.load(ROOT / 'leader.json')
setup = leader['adapter_id'] or '032c1194f04bd8133ef6f31c'
tok_dir = str(ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer')
done, skipped = [], []
for tid in sys.argv[2:]:
    try:
        mine = c.mine(tid)
        diag = da.inspect(tid)
        if not (mine.get('fit_ready') and diag.get('step')):
            skipped.append((tid[:8], 'gate'))
            continue
        ps.collect(tid, setup, tok_dir)
        done.append(tid[:8])
        print('collected', tid[:8], diag.get('mode'), flush=True)
    except Exception as exc:
        skipped.append((tid[:8], f'{type(exc).__name__}: {str(exc)[:90]}'))
        print('skipped', tid[:8], type(exc).__name__, str(exc)[:90], flush=True)
print('done', len(done), 'skipped', len(skipped))
for s in skipped:
    print(s)