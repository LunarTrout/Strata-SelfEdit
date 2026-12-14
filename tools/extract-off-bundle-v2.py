"""Build an effort-off paired bundle from official bench cases (verbatim copy), v2 naming."""
import json
import sys

src_file, out_file = sys.argv[1], sys.argv[2]
want = sys.argv[3:]
d = json.load(open(src_file, encoding='utf-8-sig'))
if isinstance(d, list):
    cs = d
elif 'cases' in d:
    cs = d['cases']
else:
    cs = [c for g in d.get('groups', []) for c in g['cases']]
by_id = {c['id']: c for c in cs}
picked = []
for k in want:
    c = by_id[k]
    picked.append({'id': k, 'held_out': False,
                   'input': c['input'] if isinstance(c['input'], dict) else {'prompt': c['input']},
                   'oracle': c.get('oracle') or {'answer': c['target']},
                   'max_tokens': c.get('max_tokens', 4096)})
bundle = {'name': out_file.split('/')[-1][:-5], 'promotion': 'diagnostic',
          'note': 'verbatim official cases at matched budget for paired confirmation',
          'source': src_file, 'reasoning_effort': 'off', 'max_tokens': 4096,
          'budget': {'max_total_tokens': 20000},
          'groups': [{'id': 'mt_pair',
                      'defaults': {'driver': {'id': 'prompt', 'version': '1'}, 'graders': [{'id': 'contains'}]},
                      'cases': picked}]}
json.dump(bundle, open(out_file, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('wrote', out_file, [c['id'] for c in picked])