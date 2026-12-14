import glob, json

for tid in ('00b80abf5b4820fe67024353',):
    d = json.load(open('trials/%s/result.json' % tid, encoding='utf-8-sig'))
    print(tid, 'summary keys', sorted(d.keys()))
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if isinstance(e, dict):
            graders = e.get('base_graders') or e.get('graders') or []
            print(' case=', e.get('case'), 'verdict=', e.get('verdict'), 'graders=', [g.get('id') for g in graders],
                  'passed=', [g.get('passed') for g in graders])
    print(' leg files:', sorted(glob.glob('trials/%s/*.json' % tid))[:12])