import glob, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import decision_audit as da

mode = sys.argv[1] if len(sys.argv) > 1 else 'missing_singleton_list'
ids = []
for f in sorted(glob.glob('trials/*/preaction-tile.json')):
    tid = Path(f).parent.name
    try:
        d = da.inspect(tid)
    except Exception:
        continue
    if d.get('mode') == mode:
        ids.append(tid)
print(mode, len(ids))
print(','.join(ids))