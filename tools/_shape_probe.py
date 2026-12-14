import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import evolution as e
import numpy as np

leader = e.g.load(ROOT / 'leader.json')
bank = e.get_bank('2f416d92647512600f5627fc,9f82bc6462b1e604278c1570'.split(','), leader)
for d in bank[:1]:
    for branch in ('source', 'donor'):
        s = e.snapshot(d, branch, 'L27')
        print(branch, type(s), [np.shape(v) for v in (s if isinstance(s, (list, tuple)) else [s])])