"""Emit a trial bundle for dyck_languages-0 + boolean_expressions-0 with experiment.source_family."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
raw = json.loads((ROOT / 'bench' / 'bbeh23.json').read_text(encoding='utf-8-sig'))
cases = raw if isinstance(raw, list) else raw['cases']
want = {'dyck_languages-0': None, 'boolean_expressions-0': None}
for c in cases:
    if c['id'] in want and want[c['id']] is None:
        want[c['id']] = c
out = []
for cid, c in want.items():
    assert c is not None, cid
    out.append({'case_id': cid, 'driver': 'pi_prompt', 'input': {'prompt': c['input']},
                'graders': [{'type': 'contains', 'value': c.get('target') or c.get('answer')}],
                'max_tokens': 8192, 'reasoning_effort': 'max'})
bundle = {'experiment': {'source_family': 'bbeh', 'notes': 'dyck fail + boolean control'}, 'cases': out}
p = ROOT / 'trials' / 'manifests' / 'dyck-boolean-inline.json'
p.write_text(json.dumps(bundle, ensure_ascii=False), encoding='utf-8')
print(p, [ (c['case_id'], str(c['graders'])[:60]) for c in out])