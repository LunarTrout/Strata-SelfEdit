"""Correct residual math for weight edits, independent of the model engine.

Target is the MEASURED DIFFERENCE y = v - b (donor output minus source output), not the donor
output itself.  For a source input x and factors (left, right) the applied displacement is
Delta = (x @ right.T) @ left with exactly one scale factor.  Residual r = ||Delta - y|| / ||y||;
the independent cross-check is ||(b + Delta) - v|| / ||v - b||.  Reference values: zero edit -> 1,
exact edit -> 0, opposite edit -> 2, equal-length orthogonal edit -> sqrt(2).
"""
import numpy as np


def finite(*xs):
    if not all(np.isfinite(x).all() for x in xs):
        raise ValueError("Nonfinite operand")


def residual(delta, y):
    """Relative residual against the measured target difference."""
    delta = np.asarray(delta, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    finite(delta,y)
    if delta.shape != y.shape:
        raise ValueError(f'shape mismatch {delta.shape} vs {y.shape}')
    ny = float(np.linalg.norm(y))
    if not np.isfinite(ny) or ny <= 0:
        return None, float(np.linalg.norm(delta - y)), True
    return float(np.linalg.norm(delta - y) / ny), float(np.linalg.norm(delta - y)), False


def cross_residual(b, v, delta):
    """Independent check: does adding Delta to the source output land on the donor output?"""
    b = np.asarray(b, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    delta = np.asarray(delta, dtype=np.float64)
    finite(b,v,delta)
    if not b.shape == v.shape == delta.shape: raise ValueError("shape mismatch")
    denom = float(np.linalg.norm(v - b))
    if not np.isfinite(denom) or denom <= 0:
        return None, float(np.linalg.norm((b + delta) - v)), True
    return float(np.linalg.norm((b + delta) - v) / denom), float(np.linalg.norm((b + delta) - v)), False


def apply(x, left, right):
    """One scale application of the factored edit to a measured input."""
    x = np.asarray(x, dtype=np.float64)
    left = np.asarray(left, dtype=np.float64)
    right = np.asarray(right, dtype=np.float64)
    finite(x,left,right)
    if left.ndim!=2 or right.ndim!=2 or left.shape[0]!=right.shape[0] or x.ndim not in (1,2): raise ValueError("bad factors")
    if x.ndim == 1:
        return (x @ right.T) @ left
    return x @ right.T @ left


def frobenius(left, right):
    """Frobenius norm of the assembled rank-r matrix, scale included."""
    left = np.asarray(left, dtype=np.float64)
    right = np.asarray(right, dtype=np.float64)
    finite(left,right)
    if left.ndim!=2 or right.ndim!=2 or left.shape[0]!=right.shape[0]:
        raise ValueError("bad rank")
    # QR keeps memory linear in width and avoids cancellation of Gram products.
    a = np.linalg.qr(left.T, mode="r")
    b = np.linalg.qr(right.T, mode="r")
    return float(np.linalg.norm(a @ b.T))


def protected_change(u_out, delta):
    """Relative change of a protected output, normalised by that output's own norm."""
    u = np.asarray(u_out, dtype=np.float64)
    d = np.asarray(delta, dtype=np.float64)
    finite(u,d)
    if u.shape != d.shape: raise ValueError("shape mismatch")
    nu = float(np.linalg.norm(u))
    if not np.isfinite(nu) or nu <= 0:
        return None, float(np.linalg.norm(d)), True
    return float(np.linalg.norm(d) / nu), float(np.linalg.norm(d)), False


def random_direction(shape, seed):
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(shape)
    return z / float(np.linalg.norm(z))


def shuffled_targets(y_list, seed):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(y_list))
    return [y_list[i] for i in idx]