"""Restore the full tensor name in a proposal whose tensor field was truncated."""
import json
import sys

path, tensor = sys.argv[1], sys.argv[2]
d = json.load(open(path, encoding='utf-8-sig'))
before = d['tensor']
d['tensor'] = tensor
out = path.replace('.json', '.fixed.json')
json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('tensor %r -> %r wrote %s keys=%s' % (before, tensor, out, sorted(d.keys())))