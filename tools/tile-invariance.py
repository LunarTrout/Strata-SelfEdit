"""Does the pre-flight dose_ratio survive tiling the same relative change? Numerical check."""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))
import adapter_math as M

RMS = {"blk.27.attn_output.weight": 0.03094099010417873}


def tiled_matrix(lefts, rights, factor):
    """Correct tiling: replicate the ASSEMBLED matrix block-wise, i.e. tile(L.T @ R, (f,f)).

    Tiling the factors separately (the earlier version) is not equivalent — tools/tile-check.py shows
    all small cases mismatch, so that transform produced artefact numbers.
    """
    L = np.asarray(lefts, dtype=float).T @ np.asarray(rights, dtype=float)
    return np.tile(L, (factor, factor))


def ratio(proposal, rms, tiling=1):
    lefts = proposal.get('lefts') or [proposal['left']]
    rights = proposal.get('rights') or [proposal['right']]
    base = np.asarray(lefts, dtype=float).T @ np.asarray(rights, dtype=float)
    out = []
    for factor in range(1, tiling + 1):
        mat = tiled_matrix(lefts, rights, factor) if factor > 1 else base
        frob = float(np.linalg.norm(mat)) / rms
        out.append(round(frob, 4))
    return out


for path in sys.argv[1:]:
    p = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    tensor = p.get('tensor') or 'blk.27.attn_output.weight'
    rms = RMS.get(tensor)
    if rms is None:
        print(path, 'no measured rms for', tensor)
        continue
    values = ratio(p, rms, 3)
    print(f"{Path(path).name} frobenius_ratio by tiles(1,2,3): {values}")