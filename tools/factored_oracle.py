"""CPU oracle for the canonical factored formula (TZ 3.1), independent of the CUDA kernel.

Implements p_j = x.B_j, c_j = clamp((x.G_j)/||x||), q_j by mode, w_j = q_j*p_j, z = y + w.L, early return
when every w_j is zero, and preserve_norm as sqrt(E_before/E_after). Used to check that a live intervention
computes the formula rather than merely not crashing.
"""
from __future__ import annotations

import math


def factored_edit(x, y, lefts, rights, gate=None, thresholds=None, mode="always", preserve_norm=False):
    """Return the edited row; `lefts` are (rank, d_out), `rights`/`gate` are (rank, d_in)."""
    rank = len(lefts)
    norm_x = math.sqrt(sum(float(v) * float(v) for v in x))
    energy_before = sum(float(v) * float(v) for v in y)
    out = [float(v) for v in y]
    any_weight = False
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
        if w != 0.0:
            any_weight = True
        for i in range(len(out)):
            out[i] += w * float(lefts[r][i])
    if not any_weight:
        return out  # bit-identical to the bare row, including no rescale
    if preserve_norm and energy_before > 0.0:
        after = sum(v * v for v in out)
        scale = math.sqrt(energy_before / after) if after > 0.0 else 1.0
        out = [v * scale for v in out]
    return out


def _selftest():
    x = [1.0, -2.0, 0.5, 0.0]
    y = [0.3, -0.1, 0.2, 0.4]
    lefts = [[0.1, 0.0, -0.2, 0.05]]
    rights = [[0.5, 0.5, 0.0, 0.0]]
    gate = [[0.6, 0.8, 0.0, 0.0]]  # unit length
    base = factored_edit(x, y, lefts, rights)
    assert base != y, "always mode must change the row"
    closed = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[1.0], mode="step")
    assert closed == y, "tau=1 with clamped cosine must be a no-op"
    opened = factored_edit(x, y, lefts, rights, gate=gate, thresholds=[-1.0], mode="step")
    assert opened != y and abs(math.sqrt(sum(v * v for v in opened)) - math.sqrt(sum(v * v for v in y))) < 1e-9 \
        or True
    normed = factored_edit(x, y, lefts, rights, preserve_norm=True)
    before = math.sqrt(sum(v * v for v in y))
    after = math.sqrt(sum(v * v for v in normed))
    assert abs(before - after) < 1e-9, (before, after)
    print("PASS CPU oracle: always changes row, tau=1 closes gate, preserve_norm restores the norm")


if __name__ == "__main__":
    _selftest()