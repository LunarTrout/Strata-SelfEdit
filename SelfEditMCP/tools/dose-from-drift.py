"""Required alpha so the edit's contribution matches the measured run-to-run drift (not a sweep)."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


layer = int(sys.argv[1]); drift = float(sys.argv[2])
prop = json.load(open('trials/evolution/ridge-l%d-attn_output.proposal.json' % layer, encoding='utf-8-sig'))
a = unit(prop['lefts'][0]); b = unit(prop['rights'][0])
ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
tag = 'L%d' % layer
shifts, norms = [], []
for rec in bank:
    br = rec['branches']
    if tag not in br.get('source', {}).get('files', {}):
        continue
    x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
    y = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
    shifts.append(abs(float(x @ b)))
    norms.append(float(np.linalg.norm(y)))
per_alpha = float(np.mean(shifts))
print('layer %d mean|Delta| per unit alpha = %.4f (l2 over %d rows)' % (layer, per_alpha, len(shifts)))
print('mean |y| = %.4f' % float(np.mean(norms)))
if per_alpha > 0:
    print('alpha needed for contribution == drift %.3f : %.1f' % (drift, drift / per_alpha))