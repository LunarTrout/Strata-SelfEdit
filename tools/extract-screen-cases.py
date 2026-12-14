"""Extract selected cases verbatim from an official bench file into a paired-trial manifest."""
import json

SRC = 'bench/bbeh23.json'
WANT = ['boardgame_qa-0', 'causal_understanding-0']
d = json.load(open(SRC, encoding='utf-8-sig'))
cases = d['cases'] if isinstance(d, dict) and 'cases' in d else d
by_id = {c['id']: c for c in cases}
picked = [by_id[k] for k in WANT if k in by_id]
manifest = {'name': 'screen-l7-boardgame', 'note': 'verbatim subset of bench/bbeh23.json for paired screening',
            'effort': 'off', 'cases': picked}
out = 'trials/evolution/screen-l7-boardgame.json'
json.dump(manifest, open(out, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('picked', [c['id'] for c in picked], 'of', WANT, '->', out)