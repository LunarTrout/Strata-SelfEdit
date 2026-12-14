"""Do the stored activation snapshots carry usable linear structure? No GPU, no verdicts needed.

For each projection job we read the f32 captures grouped by layer and report norm spread and the
mean pairwise cosine between different jobs at the same layer.  A layer whose states are nearly
parallel gives a direction nothing to separate; this decides where measurement is worth building on.
"""
import glob
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = sorted(glob.glob(str(ROOT / 'trials/projection/*/output/*.before.f32')))
by_layer = {}
for f in files:
    parts = Path(f).parts
    job = parts[-3]
    name = Path(f).name
    layer = name.split('.')[0] if name[0].isdigit() else 'unknown'
    by_layer.setdefault(layer, {})[job] = np.frombuffer(Path(f).read_bytes(), dtype='<f4').astype(np.float64)

rows = []
for layer, jobs in by_layer.items():
    if len(jobs) < 4:
        continue
    vecs = list(jobs.values())[:12]
    norms = [float(np.linalg.norm(v)) for v in vecs]
    cosines = []
    for i in range(len(vecs)):
        for j in range(i + 1, len(vecs)):
            a, b = vecs[i], vecs[j]
            n = min(len(a), len(b))
            den = np.linalg.norm(a[:n]) * np.linalg.norm(b[:n])
            if den > 0:
                cosines.append(float(np.dot(a[:n], b[:n]) / den))
    rows.append((layer, len(jobs), round(float(np.mean(norms)), 3),
                 round(float(np.std(norms) / max(np.mean(norms), 1e-9)), 4),
                 round(float(np.mean(cosines)), 4) if cosines else None))

rows.sort(key=lambda r: -(r[4] if r[4] is not None else -1))
print('layer | jobs | mean_norm | rel_spread | mean_pairwise_cosine')
for r in rows[:15]:
    print(r)