import json
from pathlib import Path

ROOT = Path('.')
targets = {'web_of_lies-0', 'word_sorting-1', 'boardgame_qa-0'}
cases = []
for f in sorted(ROOT.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in targets and c.get('input') and c.get('target') is not None:
            cases.append(c)

seen = {}
for c in cases:
    seen.setdefault(c['id'], c)
print('found:', sorted(seen))

RELAXED_CODE = '''
import json, pathlib
text = pathlib.Path("answer.txt").read_text(encoding="utf-8") if pathlib.Path("answer.txt").exists() else ""
gold = json.loads(pathlib.Path("gold.json").read_text(encoding="utf-8"))["target"]
norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum())
assert norm(gold) and norm(gold) in norm(text), "relaxed containment failed"
'''

manifest = {
    'name': 'relaxed-extraction-diagnostic',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 120000},
    'groups': [{
        'id': 'diag-g0',
        'cases': [{
            'id': cid,
            'family': 'BBEH-relaxed-diagnostic',
            'held_out': False,
            'fresh_replay': True,
            'source': {'dataset': 'BBEH', 'revision': 'local-bench-copy', 'id': cid,
                       'grader': 'declared dual: strict exact_answer plus relaxed contains',
                       'url': 'https://github.com/felix-bai/BBEH'},
            'driver': {'id': 'pi_prompt', 'version': '1'},
            'source_note': 'declared dual measurement: strict exact_answer plus relaxed containment check',
            'oracle': {'answer': str(seen[cid]['target'])},
            'graders': [{'id': 'exact_answer'}, {'id': 'final_line'}],
            'max_tokens': int(seen[cid].get('max_tokens') or 4000),
            'reasoning_effort': 'max',
            'input': {'prompt': seen[cid]['input']},
        } for cid in sorted(seen)],
    }],
}
out = ROOT / 'trials' / 'manifests' / 'relaxed-extraction-diagnostic.json'
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, 'cases', len(manifest['groups'][0]['cases']))