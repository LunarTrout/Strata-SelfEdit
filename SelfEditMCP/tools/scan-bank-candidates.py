"""Which verified captures can enlarge the contrast bank? Group by error mode and source task."""
import glob, json, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import decision_audit as da

rows = []
for f in sorted(glob.glob('trials/*/preaction-tile.json')):
    tid = f.split('\\')[-2] if '\\' in f else Path(f).parent.name
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
        diag = da.inspect(tid)
    except Exception:
        continue
    rows.append({'trial': tid, 'mode': diag.get('mode'), 'task': diag.get('task'),
                 'step': bool(diag.get('step')), 'branches': sorted(d.get('branches', {}))})

by_mode = defaultdict(list)
for r in rows:
    by_mode[r['mode']].append(r)
print('total captures:', len(rows))
for mode, items in sorted(by_mode.items(), key=lambda kv: -len(kv[1]))[:8]:
    tasks = {i['task'] for i in items}
    full = [i for i in items if {'source', 'donor', 'protected'} <= set(i['branches']) and i['step']]
    print(f"{mode}: captures={len(items)} tasks={len(tasks)} usable={len(full)}")