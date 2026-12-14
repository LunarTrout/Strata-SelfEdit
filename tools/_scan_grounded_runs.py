import os, glob
runs = [d for d in glob.glob('trials/projection/*/output') if len(glob.glob(d + '/*.f32')) >= 4]
print('runs with >=4 f32:', len(runs))
for r in runs[:6]:
    fs = sorted(os.listdir(r))
    print(r.split(os.sep)[-2][:12], 'files', len(fs), fs[:6])