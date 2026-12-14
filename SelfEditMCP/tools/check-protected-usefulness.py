"""Are the protected snapshots usable as a preserve-constraint? Norms and separation."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import evolution as e

leader = e.g.load(ROOT / 'leader.json')
bank = e.get_bank(['af7abce44566b3e4d5423076', 'b25a78ad19dfe4624258359e',
                   'b8f61c4d1e2a3b0601cfe7c2', 'ba4d46180b868e4ccce81719'], leader)
for layer in (19, 27, 35):
    norms = {}
    for role in ('source', 'donor', 'protected'):
        vals = []
        for d in bank:
            a, b = e.snapshot(d, role, f'L{layer}')
            vals.append(float(np.linalg.norm(np.asarray(a, dtype=np.float64))))
        norms[role] = round(float(np.mean(vals)), 4)
    print(f'L{layer}', norms)