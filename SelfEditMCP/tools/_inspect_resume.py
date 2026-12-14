import json
d = json.load(open('trials/manifests/replay-1fce5d497438c2e05ef53644.json'))
c = [x for g in d['groups'] for x in g['cases'] if x['id'] == 'transition-a'][0]
rm = c['input']['resume_messages']
for i, m in enumerate(rm):
    print(i, m.get('role'), type(m.get('content')).__name__, str(m.get('content'))[:60].replace('\n', ' '))