import json
for f in ('510fac7ba8819dce569b8591', '8951e7ae85a48e30b05e450d'):
    d = json.load(open('activations/' + f + '.json'))
    pr = d.get('prompt', '')
    print(f, '| label', d.get('label'), '| len', len(pr))
    print('   head:', pr[:120].replace('\n', ' '))
    print('   tail:', pr[-90:].replace('\n', ' '))