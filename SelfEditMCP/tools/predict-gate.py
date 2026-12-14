"""Single pre-run gate: decides whether a candidate deserves a long run.

Uses only measured constants from this window; prints pass/fail per candidate with reasons.
"""
REPEAT_NOISE = 3.6082      # scan_layers sham-vs-base max|d|, prefix 1658, position 1600
WITHIN_CLASS = 1.4730      # caa-shuffle-control median within-class diff norm
BETWEEN_CLASS = 0.6487     # same run, class difference
VERDICT_REPEATS = 2        # verdicts do not reproduce in one run (win 1/0 -> 0 wins / 1 loss)
BASE_DETERMINISM = False   # base at max/temp0 gave both fail and pass on identical prompt
NULLSPACE_REMOVED = 0.0013  # emit-nullspace-proposal: 2.3200 -> 2.3169 (constraint inactive)
WEIGHT_COSINE = 0.0386      # edit-in-weight-subspace: direction vs dominant weight rows


def gate(candidate, contribution_l2=None, between=None, within=None, repeats=1):
    reasons = []
    if contribution_l2 is None or contribution_l2 < REPEAT_NOISE:
        reasons.append('contribution %s < repeat noise %.4f' % (contribution_l2, REPEAT_NOISE))
    if between is not None and within is not None and between <= within:
        reasons.append('between %.4f <= within %.4f' % (between, within))
    if repeats < VERDICT_REPEATS:
        reasons.append('verdict needs >=%d repeats' % VERDICT_REPEATS)
    if not BASE_DETERMINISM:
        reasons.append('base leg not deterministic at max effort')
    if NULLSPACE_REMOVED < 0.05:
        reasons.append('null-space constraint removes only %.2f%% of norm' % (NULLSPACE_REMOVED * 100))
    if abs(WEIGHT_COSINE) < 0.1:
        reasons.append('direction nearly orthogonal to dominant weight rows (cos %.4f)' % WEIGHT_COSINE)
    return ('PASS' if not reasons else 'REJECT', reasons)


CANDIDATES = [
    {'name': 'rank1-caa alpha=1 (cabcf9fbe)', 'contribution_l2': 0.0360, 'between': BETWEEN_CLASS, 'within': WITHIN_CLASS},
    {'name': 'rank1-caa alpha=2 reflect (6e95c9db)', 'contribution_l2': 0.0719, 'between': BETWEEN_CLASS, 'within': WITHIN_CLASS},
    {'name': 'composite 2 sites x0.1 (62287425)', 'contribution_l2': 0.2291},
    {'name': 'composite 4 sites x0.5 (464ef5a2)', 'contribution_l2': 0.2291},
    {'name': 'frobenius 0.05 (29202f72)', 'contribution_l2': 0.05},
    {'name': 'frobenius 0.005 (1cc72cb3)', 'contribution_l2': 0.005},
    {'name': 'sign-flipped 0.005 (ecffda4f)', 'contribution_l2': 0.005},
    {'name': 'low-energy input (7748488c)', 'contribution_l2': 0.1455},
]

for c in CANDIDATES:
    verdict, reasons = gate(c['name'], c.get('contribution_l2'), c.get('between'), c.get('within'))
    print('%-32s %s :: %s' % (c['name'], verdict, '; '.join(reasons)))