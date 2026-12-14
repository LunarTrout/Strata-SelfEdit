"""Old vs new norm formula on the SAME input, plus a genuine rank-2 example."""
import numpy as np


def old_scale(lefts, rights):
    """Product of the first factor norms (the pre-flight band used this)."""
    return float(np.linalg.norm(np.asarray(lefts[0])) * np.linalg.norm(np.asarray(rights[0])))


def new_scale(lefts, rights):
    """Frobenius norm of the assembled matrix."""
    L = np.asarray(lefts, dtype=float)
    R = np.asarray(rights, dtype=float)
    return float(np.linalg.norm(L.T @ R))


cases = {
    'rank1_identical_rows': ([ [1.0, 2.0] ], [ [3.0, 4.0] ]),
    'rank2_dependent_rows': ([ [1.0, 2.0], [2.0, 4.0] ], [ [3.0, 4.0], [6.0, 8.0] ]),
    'rank2_independent_rows': ([ [1.0, 0.0], [0.0, 1.0] ], [ [3.0, 0.0], [0.0, 4.0] ]),
}

for name, (L, R) in cases.items():
    L = np.asarray(L, dtype=float); R = np.asarray(R, dtype=float)
    mat = L.T @ R
    sv = np.linalg.svd(mat, compute_uv=False)
    print(f"{name}: old={old_scale(L, R):.6f} new={new_scale(L, R):.6f} "
          f"sv=({', '.join(f'{s:.4f}' for s in sv)}) rank_actual={int(np.linalg.matrix_rank(mat))}")