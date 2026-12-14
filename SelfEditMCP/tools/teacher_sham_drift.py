"""Per-site sham drift inside each teacher run (matched prefix, no cross-run comparison)."""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
RUNS = {'source-528': '3490b428b1e649d79ee98f894426fb06', 'neutral-449': '593333865b2243e9b51e177ebf9084ea'}
for name, rid in RUNS.items():
    d = ROOT / 'trials' / 'projection' / rid / 'output'
    res = json.loads((d / 'result.json').read_text())
    print(name, 'prompt_tokens', res.get('prompt_tokens'), 'adapter', res.get('adapter_id'))
    for pos in ('p2', 'p3', 'p4'):
        row = []
        for L in (3, 23, 31):
            b = d / f'sham.L{L}{pos}.before.f32'
            a = d / f'sham.L{L}{pos}.after.f32'
            if b.exists() and a.exists():
                x = np.fromfile(b, dtype=np.float32)
                y = np.fromfile(a, dtype=np.float32)
                row.append((L, round(float(np.linalg.norm(y - x)), 5)))
        print(' ', pos, row)