import json
for f in ('27e37df58072c3d0c0d6913b', 'a26fba80ddefb38b7c8f45aa'):
    d = json.load(open('activations/' + f + '.json'))
    pr = d.get('prompt', '')
    print(f, 'len', len(pr), '| head:', pr[:90].replace('\n', ' '), '| tail:', pr[-70:].replace('\n', ' '))