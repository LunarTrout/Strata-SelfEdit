"""CPU oracle for the canonical factored formula (TZ 3.1), independent of the CUDA kernel.

p_j = x.B_j, c_j = clamp((x.G_j)/||x||), q_j by mode, w_j = q_j*p_j, z = y + w.L; early return when every
w_j is zero; preserve_norm rescales by sqrt(E_before/E_after). Each mode and each degenerate case has its
own assertion — no vacuous conditions.
"""
from __future__ import annotations

import math


def factored_edit(x, y, lefts, rights, gate=None, thresholds=None, mode="always", preserve_norm=False):
    rank = len(lefts)
    norm_x = math.sqrt(sum(float(v) * float(v) for v in x))
    energy_before = sum(float(v) * float(v) for v in y)
    out = [float(v) for v in y]
    weights = []
    for r in range(rank):
        p = sum(float(x[i]) * float(rights[r][i]) for i in range(len(x)))
        w = p
        if gate is not None and mode != "always":
            align = sum(float(x[i]) * float(gate[r][i]) for i in range(len(x)))
            c = align / norm_x if norm_x > 1e-12 else 0.0
            c = max(-1.0, min(1.0, c))
            tau = float(thresholds[r])
            q = (1.0 if c > tau else 0.0) if mode == "step" else max(0.0, c - tau)
            w = q * p
        weights.append(w)
    if all(w == 0.0 for w in weights):
        return out
    edited = [out[i] + sum(weights[r] * float(lefts[r][i]) for r in range(rank)) for i in range(len(out))]
    if preserve_norm and energy_before > 0.0:
        after = sum(v * v for v in edited)
        if after <= 0.0:
            return out
        scale = math.sqrt(energy_before / after)
        edited = [v * scale for v in edited]
    return edited


def _selftest():
    # Distinct values per index so lanes serving different indices cannot hide a reduction error.
    x = [1.0, -2.0, 0.5, 0.25]
    y = [0.3, -0.1, 0.2, 0.4]
    lefts = [[0.1, 0.0, -0.2, 0.05]]
    rights = [[0.5, 0.5, 0.0, 0.0]]
    gate = [[0.6, 0.8, 0.0, 0.0]]  # unit length

    always = factored_edit(x, y, lefts, rights)
    assert always != y, "always mode must change the row"

    closed_step = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[1.0], mode="step")
    assert closed_step == y, "step with tau=1 and clamped cosine must be bit-identical to the bare row"

    opened_step = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[-1.0], mode="step")
    assert opened_step != y, "step with tau=-1 must open"

    relu_closed = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[1.0], mode="relu_cos")
    assert relu_closed == y, "relu_cos with tau=1 gives q=0 and must be a no-op"

    # x.g is negative for this x and gate, so tau=0 closes relu_cos; an open case needs tau below the score.
    relu_closed_neg = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[0.0], mode="relu_cos")
    assert relu_closed_neg == y, "relu_cos with a negative cosine and tau=0 must be a no-op"
    relu_open = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[-1.0], mode="relu_cos")
    assert relu_open != y, "relu_cos with tau=-1 must scale by (cos - tau)"

    normed = factored_edit(x, y, lefts, rights, preserve_norm=True)
    before = math.sqrt(sum(v * v for v in y))
    after = math.sqrt(sum(v * v for v in normed))
    assert abs(before - after) < 1e-9, (before, after)

    zero_x = factored_edit([0.0] * 4, y, lefts, rights, gate=gate, thresholds=[0.0], mode="relu_cos")
    assert zero_x == y, "zero input must leave the row untouched under a gated mode"

    multi = factored_edit(x, y, [[0.1, 0.0, -0.2, 0.05], [0.0, 0.2, 0.0, -0.1]],
                          [[0.5, 0.5, 0.0, 0.0], [0.0, 0.0, 0.6, 0.8]])
    assert multi != y and multi != always, "two independent rank components must both contribute"

    print("PASS CPU oracle: always/step/relu_cos open+closed, preserve_norm, zero input, rank 2")


if __name__ == "__main__":
    _selftest()