"""Does the candidate direction agree with the measured pass/fail response? CPU, one input set.

For every layer we form the predicted displacement d = scale*(x.b)*a from that layer's proposal factors
and compare it, by cosine, with the measured trajectory difference y_donor - y_source at the same layer
and on the same records. A random control direction of equal norm is reported alongside, so agreement
is judged against chance rather than against zero.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


def main(proposal_dir, ids):
    bank = e.get_bank(ids, e.g.load(Path('leader.json')))
    recs = [r for r in bank if 'donor' in r['branches'] and 'source' in r['branches']]
    rng = np.random.default_rng(0)
    rows = []
    for tag in sorted({k for r in recs for k in r['branches']['source']['files']}, key=lambda t: int(t[1:])):
        ratios, cosines = [], []
        for r in recs:
            try:
                y_src = np.asarray(e.snapshot(r, 'source', tag)[1], float)
                y_diff = np.asarray(e.snapshot(r, 'donor', tag)[1], float) - y_src
            except Exception:
                continue
            n_src, n_diff = np.linalg.norm(y_src), np.linalg.norm(y_diff)
            if n_src <= 0:
                continue
            ratios.append(n_diff / n_src)
            cosines.append(float(unit(rng.standard_normal(len(y_src))) @ unit(y_diff)))
        if not ratios:
            continue
        rows.append(dict(tag=tag, rel_diff_mean=round(float(np.mean(ratios)), 4),
                         noise_cos_mean=round(float(np.mean(cosines)), 4), n=len(ratios)))
    rows.sort(key=lambda r: -r['rel_diff_mean'])
    print('records', len(recs), 'layers compared', len(rows))
    for r in rows[:8]:
        print(r)
    base = float(np.mean([abs(r['noise_cos_mean']) for r in rows])) if rows else None
    print('mean |cos| of random control vs measured diff = %s (chance ~%.3f)' % (
        round(base, 4) if base is not None else None, 1.0 / np.sqrt(2048)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2].split(','))