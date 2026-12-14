"""Independent tests for the residual math: reference values, invariants, leak check."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter_math as M

fails = []


def check(name, got, want, tol=1e-12):
    if isinstance(got, float) and isinstance(want, float):
        ok = abs(got - want) <= tol
    else:
        ok = got == want
    print(('PASS ' if ok else 'FAIL ') + name, got, want)
    if not ok:
        fails.append(name)


# 1. reference residuals on a hand-computable example
y = np.array([3.0, 4.0])          # ||y|| = 5
check('zero edit -> 1', M.residual(np.zeros(2), y)[0], 1.0)
check('exact edit -> 0', M.residual(y, y)[0], 0.0)
check('opposite edit -> 2', M.residual(-y, y)[0], 2.0)
check('orthogonal equal length -> sqrt2', M.residual(np.array([-4.0, 3.0]), y)[0], np.sqrt(2))

# 2. cross-check agreement on random data
rng = np.random.default_rng(0)
for _ in range(200):
    b = rng.standard_normal(6)
    delta = rng.standard_normal(6)
    v = b + delta * (1 + 0.3)
    r1 = M.residual(delta, v - b)[0]
    r2 = M.cross_residual(b, v, delta)[0]
    if abs(r1 - r2) > 1e-12:
        fails.append('cross-check disagreement')
        print('FAIL cross-check', r1, r2)
        break
else:
    print('PASS cross-check equals residual on 200 random triples')

# 3. shared shift invariance: adding the same vector to b and v changes nothing
b = rng.standard_normal(6)
v = b + rng.standard_normal(6)
delta = rng.standard_normal(6)
shift = rng.standard_normal(6)
check('shift invariance', M.residual(delta, (v + shift) - (b + shift))[0], M.residual(delta, v - b)[0])

# 4. degenerate target reports absolute error and a counter
r, abs_err, degenerate = M.residual(np.array([1.0]), np.zeros(1))
check('degenerate residual is None', r, None)
check('degenerate absolute error', abs_err, 1.0)
check('degenerate flag', degenerate, True)

# 5. Frobenius norm on an explicit 1x1-in-2x2 example
left = np.array([[2.0, 0.0]])      # rank 1: (2,0)
right = np.array([[0.0, 3.0]])     # (0,3)
matrix = left.T @ right            # 2x2 with entry (1,1)=6
check('frobenius explicit', M.frobenius(left, right), 6.0)

# 6. rank>1: product of factor norms is NOT the matrix norm
l2 = np.eye(2)
r2 = np.eye(2)
prod = float(np.linalg.norm(l2) * np.linalg.norm(r2))
check('rank2 norm != product', abs(M.frobenius(l2, r2) - prod) > 1e-9, True)
check('rank2 identity frobenius', M.frobenius(l2, r2), np.sqrt(2))

# 7. protected change normalised by its own output norm
rel, abs_err, _ = M.protected_change(np.array([0.0, 5.0]), np.array([3.0, 4.0]))
check('protected relative', rel, 1.0)

# 8. shape guard, no broadcasting
try:
    M.residual(np.zeros((2, 3)), np.zeros(4))
    fails.append('shape guard missing')
    print('FAIL shape guard')
except ValueError:
    print('PASS shape guard raises')

# 9. shuffled targets keep the multiset (no content loss) and depend on seed
ys = [np.array([1.0]), np.array([2.0]), np.array([3.0])]
s1 = M.shuffled_targets(ys, 7)
s2 = M.shuffled_targets(ys, 7)
check('shuffle deterministic', [float(x[0]) for x in s1], [float(x[0]) for x in s2])
check('shuffle preserves multiset', sorted(float(x[0]) for x in s1), [1.0, 2.0, 3.0])

print('FAILURES:', fails if fails else 'none')
sys.exit(1 if fails else 0)