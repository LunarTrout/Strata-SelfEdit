"""Emit a rank-1 proposal (left = output direction u, right = input direction v) for the L13 ridge mechanism."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


layer = int(sys.argv[1]) if len(sys.argv) > 1 else 13
ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
tag = 'L%d' % layer
src_x, prot_x, diffs = [], [], []
for rec in bank:
    br = rec['branches']
    if tag not in br.get('source', {}).get('files', {}):
        continue
    src_x.append(unit(np.asarray(e.snapshot(rec, 'source', tag)[0], float)))
    if 'protected' in br and tag in br['protected']['files']:
        prot_x.append(unit(np.asarray(e.snapshot(rec, 'protected', tag)[0], float)))
    if 'donor' in br and tag in br['donor']['files']:
        d = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        if np.linalg.norm(d):
            diffs.append(unit(d))
S = np.stack(src_x); P = np.stack(prot_x)
u = unit(np.mean(diffs, axis=0))
A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(S.shape[1])
v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
out = Path('trials/evolution') / ('ridge-l%d.proposal.json' % layer)
json.dump({'rank': 1, 'tensor': 'blk.%d.attn_output.weight' % layer,
           'lefts': [u.tolist()], 'rights': [v.tolist()],
           'note': 'left=response direction (output space), right=ridge input direction; protected inputs annihilated'},
          open(out, 'w', encoding='utf-8'))
print(out, 'shift=%.4f' % float(np.mean(np.abs(S @ v))) / float(np.mean([np.linalg.norm(np.asarray(e.snapshot(r, 'source', tag)[1], float)) for r in bank if tag in r['branches'].get('source', {}).get('files', {})])))