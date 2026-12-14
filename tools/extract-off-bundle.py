"""Build an effort-off paired bundle from official bench case fields (verbatim copy)."""
import json

d = json.load(open('bench/bbeh23.json', encoding='utf-8-sig'))
cs = d['cases'] if isinstance(d, dict) and 'cases' in d else None
if cs is None:
    cs = [c for g in d.get('groups', []) for c in g['cases']]
by_id = {c['id']: c for c in cs}
c = by_id['boardgame_qa-0']
print('case keys:', sorted(c.keys()))
bundle = {
    'name': 'screen-boardgame-off',
    'promotion': 'diagnostic',
    'note': 'effort-off paired check of the boardgame_qa-0 win seen in quick_eval',
    'source': 'bench/bbeh23.json (BIG-Bench Extra Hard)',
    'reasoning_effort': 'off',
    'max_tokens': 8192,
    'budget': {'max_total_tokens': 20000},
    'groups': [{
        'id': 'off_single',
        'defaults': {'driver': {'id': 'prompt', 'version': '1'}, 'graders': [{'id': 'contains'}]},
        'cases': [{
            'id': 'boardgame_qa-0',
            'held_out': False,
            'input': c['input'] if isinstance(c['input'], dict) else {'prompt': c['input']},
            'oracle': c['oracle'] if 'oracle' in c else {'answer': c['target']},
            'max_tokens': c.get('max_tokens', 8192),
        }],
    }],
}
out = 'trials/evolution/screen-boardgame-off.json'
json.dump(bundle, open(out, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('wrote', out)