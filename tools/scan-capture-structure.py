import json, glob, os, collections

dirs = sorted(glob.glob('trials/projection/*'))
print('projection dirs:', len(dirs))
sample = dirs[0]
print('sample files:', os.listdir(sample)[:12])
kinds = collections.Counter()
for d in dirs[:400]:
    files = set(os.listdir(d))
    kinds[tuple(sorted(f.split('.')[0] for f in files if not f.endswith('.tokens')))] += 1
for k, v in kinds.most_common(6):
    print(v, k)