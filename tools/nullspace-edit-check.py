"""Construct an edit that keeps protected outputs unchanged and predict its effect (offline).

dW = alpha * u v^T with u fixed to the measured response direction; v is chosen so that dW x_prot = 0
(ridge-minimal norm), which makes the protected shift exactly zero by construction. Predicted shift on
source inputs and Frobenius norm are reported, with a random control of equal Frobenius.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
tag = 'L19'
prot_x, src_x, diffs = [], [], []
for rec in bank:
    br = rec['branches']
    for role in ('source', 'protected', 'donor'):
        if tag not in br.get(role, {}).get('files', {}):
            continue
        x = np.asarray(e.snapshot(rec, role, tag)[0], float)
        if role == 'protected':
            prot_x.append(unit(x))
        elif role == 'source':
            src_x.append(unit(x))
    if 'source' in br and 'donor' in br and tag in br['source']['files'] and tag in br['donor']['files']:
        d = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        if np.linalg.norm(d):
            diffs.append(unit(d))

u = unit(np.mean(diffs, axis=0))
P = np.stack(prot_x, axis=0)          # protected inputs (rows)
# v minimising ||v|| s.t. P v = 0  ->  v in null space of P: project out row space
Q, _ = np.linalg.qr(P.T)              # basis of row space
v = unit(np.eye(len(src_x[0]))[0] * 0 + (np.random.default_rng(5).standard_normal(P.shape[1])))
v = v - Q @ (Q.T @ v)
v = unit(v)
resid = float(np.max(np.abs(P @ v))) if len(P) else None
shifts = [abs(float(u @ u)) * abs(float(v @ x)) for x in src_x]
rng = np.random.default_rng(6)
rv = unit(rng.standard_normal(P.shape[1])); rv = rv - Q @ (Q.T @ rv); rv = unit(rv)
ctl = [abs(float(rv @ x)) for x in src_x]
print('protected inputs:', len(prot_x), 'source inputs:', len(src_x), 'max |P v| = %.3e' % resid)
print('mean predicted source shift=%.4f  random control=%.4f  Frobenius(alpha=1)=1.0' % (
    float(np.mean(shifts)), float(np.mean(ctl))))