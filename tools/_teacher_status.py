import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
for n in ('teacher-source', 'teacher-neutral'):
    j = json.loads((LAB / f'{n}.job').read_text())
    rp = Path(j['job']['result_path'])
    st = None
    if rp.exists():
        try:
            st = json.loads(rp.read_text()).get('status')
        except Exception as e:
            st = f'err:{type(e).__name__}'
    print(n, j['job']['run_id'], 'result_exists', rp.exists(), st)