"""Emit a ridge proposal for any supported slot tensor (QSA attn_output or GDN ssm_out)."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


layer = int(sys.argv[1]); tensor = sys.argv[2]
ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
tag = 'L%d' % layer
src_x, src_y, prot_x, diffs = [], [], [], []
for rec in bank:
    br = rec['branches']
    if tag not in br.get('source', {}).get('files', {}):
        continue
    x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
    y = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
    src_x.append(unit(x)); src_y.append(float(np.linalg.norm(y)))
    if 'protected' in br and tag in br['protected']['files']:
        prot_x.append(unit(np.asarray(e.snapshot(rec, 'protected', tag)[0], float)))
    if 'donor' in br and tag in br['donor']['files']:
        d = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - y
        if np.linalg.norm(d):
            diffs.append(unit(d))
S = np.stack(src_x); P = np.stack(prot_x) if prot_x else np.zeros((1, S.shape[1]))
u = unit(np.mean(diffs, axis=0)) if diffs else unit(rng := np.random.default_rng(0).standard_normal(2048))
A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(S.shape[1])
v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
rel = float(np.mean(np.abs(S @ v))) / float(np.mean(src_y))
harm = float(np.mean(np.abs(P @ v))) / float(np.mean(src_y))
tag_name = tensor.split('.')[-2] if len(tensor.split('.')) > 2 else tensor
out = Path('trials/evolution') / ('ridge-l%d-%s.proposal.json' % (layer, tag_name))
json.dump({'rank': 1, 'tensor': tensor, 'lefts': [u.tolist()], 'rights': [v.tolist()],
           'note': 'ridge; predicted rel_shift per unit alpha %.4f, harm %.4f' % (rel, harm)}, open(out, 'w', encoding='utf-8'))
print(out, 'rel_shift_per_alpha=%.4f harm=%.4f n=%d' % (rel, harm, len(src_x)))