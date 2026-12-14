"""Build an effort-max paired bundle from verbatim official bench cases."""
import json
import sys

src_file, out_file = sys.argv[1], sys.argv[2]
want = sys.argv[3:]
d = json.load(open(src_file, encoding='utf-8-sig'))
cs = d['cases'] if isinstance(d, dict) and 'cases' in d else [c for g in d.get('groups', []) for c in g['cases']]
by_id = {c['id']: c for c in cs}
picked = []
for k in want:
    c = by_id[k]
    picked.append({
        'id': k,
        'held_out': False,
        'input': c['input'] if isinstance(c['input'], dict) else {'prompt': c['input']},
        'oracle': c.get('oracle') or {'answer': c['target']},
        'max_tokens': c.get('max_tokens', 8192),
    })
bundle = {
    'name': out_file.split('/')[-1][:-5],
    'promotion': 'diagnostic',
    'note': 'verbatim official cases, max effort, for a short instrumented episode',
    'source': src_file,
    'reasoning_effort': 'max',
    'max_tokens': 8192,
    'budget': {'max_total_tokens': 40000},
    'groups': [{'id': 'max_single',
                'defaults': {'driver': {'id': 'prompt', 'version': '1'}, 'graders': [{'id': 'contains'}]},
                'cases': picked}],
}
json.dump(bundle, open(out_file, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('wrote', out_file, [c['id'] for c in picked])