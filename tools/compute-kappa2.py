import glob, os, struct

def read_f32(path):
    with open(path, 'rb') as f:
        data = f.read()
    n = len(data) // 4
    return list(struct.unpack('<%df' % n, data[:4 * n]))

pairs = []
for b in glob.glob('trials/projection/*/output/*.before.f32'):
    a = b.replace('.before.f32', '.after.f32')
    if os.path.exists(a):
        pairs.append((b, a))
print('before/after pairs:', len(pairs))
rows = []
for b, a in pairs:
    vb, va = read_f32(b), read_f32(a)
    n = min(len(vb), len(va))
    diff = [va[i] - vb[i] for i in range(n)]
    norm_b = (sum(x * x for x in vb[:n])) ** 0.5
    norm_d = (sum(x * x for x in diff)) ** 0.5
    mean = sum(vb[:n]) / n
    sigma = (sum((x - mean) ** 2 for x in vb[:n]) / n) ** 0.5
    rows.append((os.path.basename(b), n, norm_b, norm_d, sigma, norm_d / max(1e-12, sigma)))
for r in sorted(rows, key=lambda x: -x[5])[:10]:
    print(r[0], 'd=%d' % r[1], 'base=%.4f' % r[2], 'diff=%.4f' % r[3], 'sigma=%.5f' % r[4], 'rho~%.2f' % r[5])