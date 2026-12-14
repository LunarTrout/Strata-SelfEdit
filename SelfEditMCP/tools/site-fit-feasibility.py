"""Is a site factor-editable at all? Fit v from its own captured input->output rows."""
import glob
import os
import sys

import numpy as np

run_dir = sys.argv[1]
tag = sys.argv[2]
out = os.path.join(run_dir, 'output')
X, Y = [], []
for inp in sorted(glob.glob(os.path.join(out, '*.%s.input.u16' % tag))):
    arm = os.path.basename(inp)[:-len('.%s.input.u16' % tag)]
    yf = inp[:-len('.input.u16')] + '.before.f32'
    if not os.path.exists(yf):
        continue
    x = np.fromfile(inp, dtype='<u2').astype(np.float64)
    y = np.fromfile(yf, dtype='<f4').astype(np.float64)
    n = min(x.size, y.size)
    X.append(x[:n]); Y.append(y[:n])
if not X:
    print('no paired rows for', tag); raise SystemExit(1)
S = np.stack(X)
print('rows', S.shape, 'output dim', Y[0].size)
# rank-1 target: unit output direction; v solves min ||S v - 1|| with ridge on inputs
target = np.ones(S.shape[0])
A = S.T @ S + 1e-2 * np.eye(S.shape[1])
v = np.linalg.solve(A, S.T @ target)
vn = float(np.linalg.norm(v))
u = v / vn if vn else v
rel = float(np.mean(np.abs(S @ u))) / float(np.mean(np.abs(Y[0])))
print('|v|=%.4f rel_shift_per_alpha=%.6f  input_rms=%.4f output_rms=%.4f' % (vn, rel, np.sqrt(np.mean(S ** 2)), np.sqrt(np.mean(Y[0] ** 2))))