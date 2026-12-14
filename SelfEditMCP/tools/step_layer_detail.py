"""Per-pair detail at one layer on the fit split (no validation selection)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from step_signal import observations, vectors, np


def main(split, layer):
    groups = observations(split)
    x = vectors(groups, layer, 0)
    diff = x[:, 0].mean(1) - x[:, 1].mean(1)
    gate = diff.sum(0) - diff
    scores = np.einsum('nk,nsrk->nsr', gate, x)
    gap = scores[:, 0].mean(1) - scores[:, 1].mean(1)
    noise = np.abs(scores[:, :, 0] - scores[:, :, 1]).max(1)
    rows = [dict(index=int(g['good'][0]), gap=float(gap[i]), repeat_range=float(noise[i]),
                 margin=float(gap[i] - noise[i])) for i, g in enumerate(groups)]
    rows.sort(key=lambda r: -abs(r['margin']))
    print(json.dumps({'split': split, 'layer': layer, 'n_pairs': len(rows),
                      'above_noise': int(sum(r['gap'] > r['repeat_range'] for r in rows)),
                      'below_noise': int(sum(r['gap'] < -r['repeat_range'] for r in rows)),
                      'rows': rows}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))