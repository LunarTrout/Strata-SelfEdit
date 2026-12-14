import os, glob, json, collections

dirs = [d for d in glob.glob('trials/projection/*') if os.path.isdir(d)]
print('projection dirs:', len(dirs))
kinds = collections.Counter()
for d in dirs[:600]:
    kinds[tuple(sorted(os.listdir(d)))] += 1
for k, v in kinds.most_common(8):
    print(v, k)
d0 = dirs[0]
print('sample:', d0)
for f in sorted(os.listdir(d0)):
    p = os.path.join(d0, f)
    print(' -', f, os.path.getsize(p))