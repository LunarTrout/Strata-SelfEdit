"""List captured tiles with their mode and source task, then propose a bank with distinct tasks."""
import glob, json, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import decision_audit as da

rows = []
for f in sorted(glob.glob('trials/*/preaction-tile.json')):
    tid = Path(f).parent.name
    try:
        diag = da.inspect(tid)
    except Exception:
        continue
    rows.append((tid, diag.get('mode'), str(diag.get('task'))[:10]))

by_mode = defaultdict(list)
for tid, mode, task in rows:
    by_mode[mode].append((tid, task))

print('total tiles', len(rows))
best = None
for mode, items in by_mode.items():
    seen = {}
    for tid, task in items:
        seen.setdefault(task, tid)
    print(f"{mode}: {len(items)} tiles, {len(seen)} distinct tasks")
    if best is None or len(seen) > len(best[1]):
        best = (mode, list(seen.values()))
if best:
    print('proposed bank mode:', best[0])
    print(','.join(best[1]))