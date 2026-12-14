import json,pathlib
d=json.loads(pathlib.Path('trials/manifests/replay-4967816e6e5a3103b8a1310a.json').read_text(encoding='utf-8-sig'))
c=[x for g in d['groups'] for x in g['cases'] if x['id']=='transition-a'][0]
tc=c['oracle']['tests_code']
pathlib.Path('tools/_ta_oracle.txt').write_text(tc,encoding='utf-8')
print(len(tc)); print(tc[:600])
