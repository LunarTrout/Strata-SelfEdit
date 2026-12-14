"""Offline norms between arm snapshots (same prefix, same position)."""
import sys
from pathlib import Path
import numpy as np
d = Path(sys.argv[1])
pos = sys.argv[2]
for L in sys.argv[3].split(','):
    base = np.fromfile(d / f'base.L{L}{pos}.before.f32', dtype=np.float32)
    for arm in ('sham', 'source', 'neutral', 'rollback'):
        p = d / f'{arm}.L{L}{pos}.before.f32'
        if p.exists():
            x = np.fromfile(p, dtype=np.float32)
            print(f'L{L} {pos} {arm:8s} delta_vs_base={float(np.linalg.norm(x - base)):.5f} norm={float(np.linalg.norm(x)):.4f}')