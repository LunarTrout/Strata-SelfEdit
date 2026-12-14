import json, sys
src, dst = sys.argv[1], sys.argv[2]
p = json.load(open(src, encoding='utf-8-sig'))
p['lefts'] = [[-x for x in p['lefts'][0]]]
p['note'] = p.get('note', '') + ' | sign-flipped for opposite-intervention control'
json.dump(p, open(dst, 'w', encoding='utf-8'))
print(dst)