"""Validate the tiling transform on small matrices and report both norms for a real rank-2 proposal."""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import adapter_math as M


def tile_rows(rows, factor):
    out = []
    for row in rows:
        tiled = list(row) * factor
        out.extend([tiled] * factor)
    return out


def check_small():
    rng = np.random.default_rng(0)
    for rank, n, m in [(1, 3, 2), (2, 3, 2), (2, 2, 2), (1, 1, 4)]:
        L = rng.standard_normal((rank, n))
        R = rng.standard_normal((rank, m))
        base = L.T @ R
        for factor in (2, 3):
            Lt = np.asarray(tile_rows([list(r) for r in L], factor))
            Rt = np.asarray(tile_rows([list(r) for r in R.T], factor))
            product_tiled = Lt.T @ Rt if Lt.shape[1] == Rt.shape[0] else None
            expected = np.tile(base, (factor, factor))
            ok = product_tiled is not None and np.allclose(product_tiled, expected)
            print(f"rank={rank} n={n} m={m} tiles={factor} matches_block_tile={ok}")
            if not ok and product_tiled is not None:
                print('  got', product_tiled.tolist(), 'expected', expected.tolist())


def report(path):
    p = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    lefts = np.asarray(p.get('lefts') or [p['left']], dtype=float)
    rights = np.asarray(p.get('rights') or [p['right']], dtype=float)
    matrix = lefts.T @ rights
    frob = float(np.linalg.norm(matrix))
    prod = float(np.linalg.norm(lefts[0]) * np.linalg.norm(rights[0])) if len(lefts) == 1 else None
    sv = np.linalg.svd(matrix, compute_uv=False)
    print(f"rank={len(lefts)} matrix_shape={matrix.shape} frobenius={frob:.6f} sv_max={sv[0]:.6f} sv_min={sv[-1]:.6f}")
    print(f"product_of_first_factors={prod} (only meaningful for rank 1)")
    print(f"bound: ||L.T R||_F <= min(||L||_F ||R||_F, ||L||_2 ||R||_2 * sqrt(rank)) =",
          f"{min(float(np.linalg.norm(lefts) * np.linalg.norm(rights)), float(np.linalg.norm(lefts, 2) * np.linalg.norm(rights, 2) * np.sqrt(len(lefts)))):.6f}")


if __name__ == '__main__':
    check_small()
    for path in sys.argv[1:]:
        report(path)