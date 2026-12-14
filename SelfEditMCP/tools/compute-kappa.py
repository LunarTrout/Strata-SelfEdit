import glob, os, struct

def read_f32(path):
    with open(path, 'rb') as f:
        data = f.read()
    n = len(data) // 4
    return list(struct.unpack('<%df' % n, data[:4 * n]))

dirs = [d for d in glob.glob('trials/projection/*') if os.path.isdir(d)]
found = []
for d in dirs:
    b = os.path.join(d, '00-base.proj.row0.before.f32')
    a = os.path.join(d, '00-base.proj.row0.after.f32')
    if os.path.exists(b) and os.path.exists(a):
        found.append((d, b, a))
print('dirs with before/after:', len(found))
for d, b, a in found[:5]:
    vb = read_f32(b)
    va = read_f32(a)
    n = min(len(vb), len(va))
    diff = [va[i] - vb[i] for i in range(n)]
    norm_b = sum(x * x for x in vb[:n]) ** 0.5
    norm_d = sum(x * x for x in diff) ** 0.5
    mean = sum(vb[:n]) / n
    var = sum((x - mean) ** 2 for x in vb[:n]) / n
    sigma = var ** 0.5
    print(os.path.basename(d)[:16], 'd=%d' % n, 'norm_base=%.4f' % norm_b, 'norm_diff=%.4f' % norm_d, 'sigma=%.5f' % sigma,
          'rho_if_class=%.2f' % (norm_d / max(1e-9, sigma)))