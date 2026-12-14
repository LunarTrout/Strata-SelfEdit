"""Alternative mechanism: intervene AT THE FORK (first divergence) instead of the prompt end."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from step_signal import observations, vectors, np, D, pt, labels


def fork_position(index, layer):
    groups = {g['good'][0]: g for g in observations('fit')}
    g = groups[index]
    a = Path(g['good'][2]).parent / 'prompt.tokens'
    b = Path(g['bad'][2]).parent / 'prompt.tokens'
    ta = list(map(int, a.read_text().split(',')))
    tb = list(map(int, b.read_text().split(',')))
    pos = next((i for i in range(min(len(ta), len(tb))) if ta[i] != tb[i]), None)
    return ta, pos


def main(index, layer):
    import paired_intervention as pi
    ta, pos = fork_position(index, layer)
    groups = sorted(observations('fit'), key=lambda g: g['good'][0])
    train = groups[:16]
    assert index not in [g['good'][0] for g in train], 'held-out required'
    a, b = pi.fit(train, layer)
    path = D / ('fork-%d-L%d' % (index, layer))
    path.mkdir(exist_ok=True)
    y, sy, n, sn = labels()
    refs = {}
    rng = np.random.default_rng(42)
    raw_r = rng.standard_normal(len(a))
    r = raw_r * (np.linalg.norm(a) / np.linalg.norm(raw_r))
    for arm, vec in [('positive', a), ('negative', -a), ('random', r)]:
        f = path / (arm + '.json')
        raw = json.dumps(dict(lefts=[vec.tolist()], rights=[b.tolist()], rank=1,
                              tensor='blk.%d.attn_output.weight' % layer), allow_nan=False)
        if f.exists() and f.read_text() != raw:
            raise RuntimeError('plan changed')
        f.write_text(raw)
        refs[arm] = dict(site=dict(kind='rank1', ref=str(f)))
    refs['sham'] = dict(site=dict(kind='self'))
    plan = dict(targets=dict(site=dict(operation='qsa_output', position=pos, layer=layer)),
                arms=dict(refs.items()))
    rec = path / 'run.job'
    if not rec.exists():
        job = pt.start_circuit_diagnostic('c3b76930ba8983be87fe46a0', ta, plan)
        rec.write_text(json.dumps(job))
    job = json.loads(rec.read_text())
    result = Path(job['result_path'])
    deadline = time.monotonic() + 420
    while not result.exists():
        if time.monotonic() > deadline:
            raise RuntimeError(job['log_path'])
        time.sleep(1)
    out = result.parent
    values = {}
    for f in sorted(out.glob('*.logits')):
        z = np.fromfile(f, '<f4')
        values[f.stem.split('-', 1)[1]] = float(z[y] - z[n])
    print(json.dumps(dict(index=index, layer=layer, tokens=len(ta), fork_pos=pos,
                          gaps=values), indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]))