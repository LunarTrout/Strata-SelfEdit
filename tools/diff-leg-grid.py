"""Where do base and candidate grids differ on one identical-input leg? Offsets and counts."""
import json
import sys


def grid(path):
    d = json.load(open(path, encoding='utf-8-sig'))
    f = d.get('files', {})
    return f


a = grid(sys.argv[1])
b = grid(sys.argv[2])
keys = sorted(set(a) | set(b))
print('keys a=%d b=%d union=%d' % (len(a), len(b), len(keys)))
same = diff = 0
for k in keys:
    va, vb = a.get(k), b.get(k)
    if va == vb:
        same += 1
    else:
        diff += 1
        print('DIFF %s' % k)
print('identical %d differing %d' % (same, diff))