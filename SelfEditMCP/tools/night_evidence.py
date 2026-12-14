"""Audit pre-intervention window without changing historical verdicts."""
import datetime,collections,json,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def window(p):
    t=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()
    return "2026-12-13T17:35:56" <= t < "2026-12-13T23:00:00"
quick=collections.Counter()
cases=collections.Counter()
for f in (root/'trials/jobs').glob('*.json'):
    if not window(f):continue
    a=read(f)
    if a['kind']!='quick_eval':continue
    for v in (a.get('result') or {}).get('rows',[]):
        quick[v['verdict']]+=1
        cases[v['case']]+=1
formal=collections.Counter()
states=collections.Counter()
tokens=0
for f in (root/'trials').glob('*/state.json'):
    if not window(f):continue
    a=read(f)
    states[a["status"]]+=1
    tokens+=(a.get('summary') or {}).get('tokens_spent',0)
    if not a.get('adapter_id') or not (f.parent/'result.json').is_file():continue
    for v in read(f.parent/'result.json').get('pairs',[]):formal[v['verdict']]+=1
proofs=[]
for f in (root/'trials/projection').glob('*/output/01-patch.after.f32'):
    if not (f.parent/'result.json').is_file():continue
    r=read(f.parent/'result.json')
    if not r.get("projection"):continue
    before=np.fromfile(f.with_name('01-patch.before.f32'),'<f4')
    proofs.append(dict(run=f.parent.parent.name,flag=r['cases'][1]['selfedit'],
        equals_donor=hashlib.sha256(f.read_bytes()).hexdigest()==r['projection']['donor_sha256'],
        delta=float(np.linalg.norm(before-np.fromfile(f,'<f4')))))
print(json.dumps(dict(window_utc="13 Dec 17:35:56 to 23:00 by last write",quick_rows=quick,
    quick_cases=cases,states=states,paired_rows=formal,runner_tokens=tokens,
    projection_checks_all_dates=proofs),indent=2))
