"""Per-layer sham/rollback magnitudes from a scan_layers run (noise floor per site)."""
import sys
from pathlib import Path
import numpy as np
d = Path(sys.argv[1])
rows = {}
for f in sorted(d.glob('*.before.f32')):
    stem = f.name.split('.before')[0]
    arm, site = stem.split('.', 1)
    x = np.fromfile(f, dtype=np.float32)
    base = d / f'base.{site}.before.f32'
    if not base.exists():
        continue
    b = np.fromfile(base, dtype=np.float32)
    rows.setdefault(site, {})[arm] = (round(float(np.linalg.norm(x - b)), 5), round(float(np.linalg.norm(b)), 4))
for site in sorted(rows):
    print(site, rows[site])