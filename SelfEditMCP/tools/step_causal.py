"""Universal causal-influence check for a correct-vs-wrong step preference (prepared, not run here).

Method (one prefix, four arms, two labels):
  base      : no edit                       -> reference preference gap g0
  plus      : W + a * u v^T                  -> g+
  minus     : W - a * u v^T                  -> g-   (opposite small intervention)
  sham      : W + a * u_r v_r^T (same norms) -> g_s  (magnitude control)
Preference gap is the verifier-derived quantity log P(Yes) - log P(No) on the SAME prompt prefix as the
sibling steps differ only in the proposed step. Causal influence of u requires, per pair and layer:
  sign(g+ - g-) equals the correct-step direction,
  |g+ - g-| > max(|g_s - g_sham_repeat|, repeat range of base),
  and the effect must reproduce across independent random seeds and both sibling orderings.
Order is varied by arm index; rollback arm restores base within tolerance; nothing here binds an adapter.
"""
import json
from pathlib import Path

import numpy as np


def arms(direction, seed=0, scale=1.0):
    """Build arm names and their scalar multipliers, keeping magnitudes equal by construction."""
    n = float(np.linalg.norm(direction))
    rng = np.random.default_rng(seed)
    r = rng.standard_normal(len(direction))
    r *= n / max(float(np.linalg.norm(r)), 1e-12)
    return [("base", 0.0), ("plus", scale), ("minus", -scale), ("sham", scale, r), ("rollback", 0.0)]


def gap(logits, yes, no):
    """Log odds for disjoint sets of single-token alternatives."""
    y,n = np.atleast_1d(yes),np.atleast_1d(no)
    z = np.asarray(logits,dtype=float)
    if z.ndim!=1 or not np.isfinite(z).all() or not y.size or not n.size:
        raise ValueError("Invalid logits or empty labels")
    ids=np.concatenate([y,n])
    if not np.issubdtype(ids.dtype,np.integer) or len(set(ids))!=len(ids) or min(ids)<0 or max(ids)>=len(z):
        raise ValueError("Distinct in-vocabulary token IDs required")
    return float(np.logaddexp.reduce(z[y])-np.logaddexp.reduce(z[n]))


def evaluate(per_arm_gaps, repeat_ranges, tolerance=0.0):
    """Rows are two or more counterbalanced repetitions, columns good/bad.
    Measure whether BOTH signs help over the base for opposite labels.
    No attribution of causality from one pair. This is a conservative screen.
    """
    required=('base','plus','minus','sham','rollback')
    data=[np.asarray(per_arm_gaps[k],dtype=float) for k in required]
    shape=data[0].shape
    if len(shape)!=2 or shape[1]!=2 or shape[0]<2 or any(a.shape!=shape or not np.isfinite(a).all() for a in data):
        raise ValueError("Need aligned replicated [good,bad] rows in each arm")
    base,plus,minus,random,rollback=data
    ranges=np.asarray(repeat_ranges,float)
    if not ranges.size or not np.isfinite(ranges).all() or (ranges<0).any() or not np.isfinite(tolerance) or tolerance<0:
        raise ValueError("Need independent nonnegative noise estimates")
    ref=(base+rollback)/2
    sign=np.array([1.,-1.])
    response=np.minimum((plus-ref)*sign,(ref-minus)*sign)
    controls=np.maximum(abs(random-ref),abs(base-rollback))
    threshold=np.maximum(controls,max(tolerance,float(ranges.max())))
    return dict(response=response.tolist(),threshold=threshold.tolist(),
                passes_local_screen=bool(np.all(response>threshold)),
                evidence="Only local preference, not behavioral transfer")


def plan_pairs(records, layers):
    """One (good, bad) record × layer grid; no validation data is used for direction fitting."""
    return [dict(key=r['key'], index=r['index'], layers=list(layers)) for r in records]


if __name__ == '__main__':
    import sys
    print(json.dumps({'prepared': True, 'arms': [a[0] for a in arms(np.ones(4))],
                      'transfer_json_present': (Path(__file__).resolve().parents[1] / 'trials/step-lab/transfer.json').exists()}))