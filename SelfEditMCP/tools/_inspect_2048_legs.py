import json
c = json.load(open('trials/54d10c9be7b75f051af0d0f3/regression-2048-move-ws.candidate.json'))
b = json.load(open('trials/54d10c9be7b75f051af0d0f3/regression-2048-move-ws.base.json'))
for name, d in (('cand', c), ('base', b)):
    ev = d.get('events', [])
    print(name, 'n_events', len(ev))
    for i, e in enumerate(ev[:6]):
        act = e.get('action', {}) if isinstance(e, dict) else {}
        obs = str(e.get('observation', ''))[:60]
        print('  ', i, act.get('tool'), str(act.get('args', {}))[:70].replace('\n', ' '), '| obs', obs.replace('\n', ' '))