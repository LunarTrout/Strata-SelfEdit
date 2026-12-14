"""How many bank rows carry a donor difference per layer tag? Real pass-vs-fail availability."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evolution as e

ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
print('records', len(bank))
counts = {}
for rec in bank:
    br = rec.get('branches', {})
    for tag, spec in br.items():
        if isinstance(spec, dict) and 'files' in spec:
            c = counts.setdefault(tag, {'source': 0, 'donor': 0, 'protected': 0})
            for key in ('source', 'donor', 'protected'):
                if tag in spec.get('files', {}) if isinstance(spec.get('files'), dict) else False:
                    pass
    files = {k: set(v.get('files', {}).keys()) if isinstance(v, dict) else set() for k, v in br.items()}
    tags = sorted(set().union(*files.values())) if files else []
    for tag in tags:
        c = counts.setdefault(tag, {'source': 0, 'donor': 0, 'protected': 0})
        if 'source' in files and tag in files['source']:
            c['source'] += 1
        if 'donor' in files and tag in files['donor']:
            c['donor'] += 1
        if 'protected' in files and tag in files['protected']:
            c['protected'] += 1
for tag in sorted(counts, key=lambda t: -counts[t]['donor'])[:12]:
    print(tag, counts[tag])