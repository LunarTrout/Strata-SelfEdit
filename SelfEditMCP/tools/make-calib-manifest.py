import json

src = json.load(open('trials/manifests/hard-fail-even.json', encoding='utf-8-sig'))
cases = src['groups'][0]['cases']
target = [c for c in cases if c['id'] == 'arc-0bb8deee-r0']  # placeholder, replaced below
# rebuild from the sourced packages we already measured
probe = json.load(open('trials/manifests/arc-instability-probe.json', encoding='utf-8-sig'))
pcases = probe['groups'][0]['cases']
fail_case = [c for c in pcases if c['id'] == 'arc-05269061-r0'][0]
ctrl_case = [c for c in cases if c['id'] == 'arc-0b17323b'][0]

a = dict(fail_case); a['id'] = 'arc-05269061-a'
b = dict(fail_case); b['id'] = 'arc-05269061-b'
ctrl = dict(ctrl_case); ctrl['regression'] = True
out = dict(src)
out['max_tokens'] = 12000
out['groups'][0]['cases'] = [a, b, ctrl]
json.dump(out, open('trials/manifests/calib-repeat-12k.json', 'w', encoding='utf-8'), indent=2)
print([c['id'] for c in out['groups'][0]['cases']], [c.get('regression', False) for c in out['groups'][0]['cases']])