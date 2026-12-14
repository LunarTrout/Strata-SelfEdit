"""Which archived trials already yield a clean contrast for the builder? No GPU needed."""
import glob, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c
import decision_audit as da

runtime = sys.argv[1] if len(sys.argv) > 1 else None
ready = []
for f in sorted(glob.glob('trials/*/result.json')):
    tid = Path(f).parent.name
    try:
        d = __import__('json').load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    ident = ((d.get('summary') or {}).get('identity') or {})
    if runtime and ident.get('trial_runtime') != runtime:
        continue
    try:
        mine = c.mine(tid)
        diag = da.inspect(tid)
    except Exception:
        continue
    if mine.get('fit_ready') and diag.get('step'):
        ready.append((tid, diag.get('mode'), str(diag.get('task'))[:8], mine['matched'][0]['source'],
                      mine['matched'][0]['donor'], mine.get('controls')))

print('fit_ready trials:', len(ready))
for r in ready[:10]:
    print(r)