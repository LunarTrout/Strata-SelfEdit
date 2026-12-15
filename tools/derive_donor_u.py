"""Donor-only u derivation + matching criterion (offline prep).

Single PASS-FAIL contract per Vlad (docs/A1_TRACE_ONLY_OFF_READINESS.md):
  - u = normalize(mean(y_PASS) - mean(y_FAIL)) over >=2 distinct natural pairs.
  - NO sign-per-task: u <-> -u leaves y - alpha*u*(u^T y) unchanged.
  - Threshold rule FIXED before independent controls; controls only verify.
  - One OFF row = engineering check, not donor panel.

This script codifies the math so execution is immediate once real activation
captures (x fp16 / y float at a non-L23 GDN ssm_out site) arrive. Synthetic
self-test verifies normalize/mean/projection/threshold logic offline.
"""
from __future__ import annotations
import math


def normalize(v):
    n = math.sqrt(sum(x * x for x in v))
    if n == 0.0:
        raise ValueError("zero-norm direction")
    return [x / n for x in v]


def mean_vec(rows):
    if not rows:
        raise ValueError("empty panel")
    d = len(rows[0])
    out = [0.0] * d
    for r in rows:
        if len(r) != d:
            raise ValueError("ragged activation matrix")
        for i, x in enumerate(r):
            out[i] += x
    return [x / len(rows) for x in out]


def derive_u(y_pass_rows, y_fail_rows):
    """u = normalize(mean(y_PASS) - mean(y_FAIL)). Sign is irrelevant (u<->-u invariant)."""
    diff = [a - b for a, b in zip(mean_vec(y_pass_rows), mean_vec(y_fail_rows))]
    return normalize(diff)


def match_score(u, y):
    return sum(a * b for a, b in zip(u, y))


def relative_alpha(u, y, d):
    """Dose for projection edit y' = y - alpha*u*(u^T y) as a RELATIVE dose.
    Per research (Steering Strength / CAA): absolute scale does not transfer between
    axes/models, so the displacement magnitude alpha*|u^T y| is set to a fraction d
    of the typical signal norm |y|. Returns alpha."""
    uy = abs(match_score(u, y))
    if uy == 0.0:
        raise ValueError("zero projection onto u")
    return d * math.sqrt(sum(x * x for x in y)) / uy


def apply_criterion(u, threshold, pos_controls, neg_controls):
    """Threshold FIXED before controls. Positive controls must match (p>=threshold);
    negative controls must not (p<threshold). Returns (ok, details)."""
    pos_ok = all(match_score(u, y) >= threshold for y in pos_controls)
    neg_ok = all(match_score(u, y) < threshold for y in neg_controls)
    return (pos_ok and neg_ok), {"pos_ok": pos_ok, "neg_ok": neg_ok}


def _selftest():
    # Synthetic: PASS and FAIL differ along a known direction e0.
    d = 4
    u_true = normalize([1.0, 0.0, 0.0, 0.0])
    y_pass = [[2.0, 0.5, 0.0, 0.0], [2.4, 0.5, 0.0, 0.0]]
    y_fail = [[0.3, 0.5, 0.0, 0.0], [0.1, 0.5, 0.0, 0.0]]
    u = derive_u(y_pass, y_fail)
    # direction should align with e0 (sign may flip; invariant => irrelevant)
    assert abs(abs(match_score(u, u_true)) - 1.0) < 1e-9, "u not aligned to contrast axis"
    # threshold fixed before controls
    threshold = 1.0
    pos = [[2.0, 0.5, 0.0, 0.0]]
    neg = [[0.3, 0.5, 0.0, 0.0]]
    ok, det = apply_criterion(u, threshold, pos, neg)
    assert ok and det["pos_ok"] and det["neg_ok"], "criterion failed on synthetic separation"
    # relative dose: displacement alpha*|u^T y| == d*|y|
    y0 = [2.0, 0.5, 0.0, 0.0]
    a = relative_alpha(u, y0, 0.1)
    disp = a * abs(match_score(u, y0))
    assert abs(disp - 0.1 * math.sqrt(sum(x * x for x in y0))) < 1e-9, "relative dose mismatch"
    # sign-invariance is a property of the EDIT y-alpha*u*(u^T y) (unchanged under u<->-u),
    # not of the matching score; threshold is calibrated on the donor train for the chosen sign.
    return "DERIVE_DONOR_U_SYNTHETIC_CPU_OK"


if __name__ == "__main__":
    print(_selftest())