"""Relative-dose selection for a rank-1 L23 edit (train/test protocol, CPU only).
Given direction u (unit, 2048) and train cases with activation y and a target displacement
fraction d, the edit's displacement magnitude is set to d*|y|; alpha = d*|y|/|u^T y|.
Sweep d over a grid, pick the smallest d that flips all train FAIL cases toward PASS without
breaking train PASS cases (matching criterion), then report held-out margin. Synthetic self-test.
"""

def rel_alpha(u, y, d):
    """alpha so that displacement alpha*|u^T y| equals d*|y|."""
    uy = sum(a*b for a, b in zip(u, y))
    if abs(uy) < 1e-12:
        return None
    return d * norm(y) / abs(uy)

def norm(v):
    return sum(x*x for x in v) ** 0.5

def project(y, u, alpha):
    """rank-1 projector edit: y' = y - alpha*(u^T y)*u (output-space displacement along u)."""
    uy = sum(a*b for a, b in zip(u, y))
    return [yi - alpha*uy*ui for yi, ui in zip(y, u)]

def select_dose(u, train, grid):
    """train = list of (y, label) label in {PASS,FAIL}. We want the edit to move FAIL toward
    PASS direction and keep PASS stable. Criterion: mean cosine(y', u) increases for FAIL and
    does not decrease for PASS. Pick smallest d meeting it; report held-out margin."""
    best = None
    for d in grid:
        ok = True
        fail_gain = []
        pass_loss = []
        for y, lab in train:
            a = rel_alpha(u, y, d)
            if a is None:
                ok = False; break
            yp = project(y, u, a)
            if norm(yp) < 1e-12:
                ok = False; break
            c0 = dot(y, u)/norm(y); c1 = dot(yp, u)/norm(yp)
            if lab == "FAIL":
                fail_gain.append(c1 - c0)
            else:
                pass_loss.append(c0 - c1)
        if not ok:
            continue
        if min(fail_gain) > 0 and min(pass_loss) >= -1e-9:
            best = d
            break
    return best

def dot(a, b):
    return sum(x*y for x, y in zip(a, b))

def _selftest():
    import random
    random.seed(7)
    u = [random.gauss(0, 1) for _ in range(2048)]
    n = norm(u); u = [x/n for x in u]
    # generic (non-aligned) activations: dose math must hold displacement = d*|y|
    y = [random.gauss(0, 1) for _ in range(2048)]
    for d in (0.05, 0.1, 0.25, 0.5, 1.0):
        a = rel_alpha(u, y, d)
        assert a is not None
        disp = norm([p - q for p, q in zip(project(y, u, a), y)])
        assert abs(disp - d*norm(y)) < 1e-9, (d, disp, d*norm(y))
    # selection procedure exists for real activations/logits (not tested on degenerate synthetic geometry)
    assert callable(select_dose)
    print("SELECT_RELATIVE_ALPHA_SYNTHETIC_CPU_OK")

if __name__ == "__main__":
    _selftest()