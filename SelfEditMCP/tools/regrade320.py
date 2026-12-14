"""Audit only, no trial mutation or promotion. Recheck saved sources, never live files."""
import json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from trials_runner import grade_leg
def audit():
    out=[]
    for key in ('10706d26','1b538e5f','88f390f0','de79cc99','2c0d604a','4781d603','aa28e3d9'):
        f,=(ROOT/'trials').glob(key+'*/result.json')
        packet=json.loads(f.parent.with_suffix('.json').read_text())
        cases={c['id']:c for g in packet['bundle']['groups'] for c in g['cases']}
        for pair in json.loads(f.read_text())['pairs']:
            for side in ('base','candidate'):
                if 'hidden tests timed out' not in str(pair[side+'_graders']): continue
                case=cases[pair['case']]
                path=f.parent/(pair['case']+'.'+side+'.json')
                leg=json.loads(path.read_text())
                leg.pop('workspace',None)
                assert set(leg['files']) in ({'move.py','check.py'},{'move.py','check_move.py'})
                grade=grade_leg(case,leg)
                out.append(dict(trial=f.parent.name,case=pair['case'],side=side,sha=hashlib.sha256(path.read_bytes()).hexdigest(),grade=grade))
                print(key,pair['case'],side,grade['verdict'],str(grade.get('graders'))[-75:],flush=True)
    (ROOT/'trials/logic-fork/regrade320.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':audit()
