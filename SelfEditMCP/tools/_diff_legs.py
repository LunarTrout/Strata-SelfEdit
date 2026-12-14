import json
r = json.load(open('trials/10b1b774883d438c8af79dd2/result.json'))
for p in r['pairs']:
    def last(c):
        t = (c.get('content') or '').strip().splitlines()
        return t[-1][:70] if t else ''
    print(p['case'], '| base:', last(p['base']), '| cand:', last(p['candidate']))