"""Is there a clean contrast in an archived trial, i.e. can paired_states.collect run on it?"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c
import decision_audit as da

for tid in sys.argv[1:]:
    try:
        mine = c.mine(tid)
        diag = da.inspect(tid)
        print(tid[:8], 'fit_ready=', mine['fit_ready'], 'matched=', mine.get('matched'),
              'controls=', mine.get('controls'), 'mode=', diag.get('mode'), 'task=', str(diag.get('task'))[:8])
    except Exception as exc:
        print(tid[:8], 'ERROR', type(exc).__name__, str(exc)[:120])