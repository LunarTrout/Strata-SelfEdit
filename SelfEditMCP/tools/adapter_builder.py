"""Weight-edit builder for Qwen4-35B-A3B: audit measured pairs, build a low-rank correction, report it.

Mathematics fixed per MATH-CHECK-01 (see tools/adapter_math.py and tools/test_adapter_math.py):
  * the target is the measured difference y = v - b (donor output minus source output), never v;
  * residual r = ||Delta - y|| / ||y|| with Delta = (x @ right.T) @ left applied once, in float64;
  * every fold rebuilds projections, factors, normalisations AND the control from the remaining data,
    split by source TASK (not trial id), so an excluded record cannot influence that fold's weights;
  * controls: zero edit (r = 1), random direction of matched Frobenius norm, shuffled targets,
    each over several seeds; degenerate targets report absolute error plus a counter;
  * protected change is normalised by the protected output's own norm, and rank>1 reports the
    Frobenius norm of the assembled matrix instead of a product of factor norms.

CLI:
  audit  --trials <ids>                      what the measured data can support
  build  --trials <ids> --layers ... --ranks ... --rate ... [--emit out.json]
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import adapter_math as M


def load_bank(trials):
    import evolution
    leader = evolution.g.load(ROOT / 'leader.json')
    return leader, evolution.get_bank(list(trials), leader)


def audit(trials):
    import decision_audit as da
    leader, bank = load_bank(trials)
    rows = []
    for d in bank:
        diag = da.inspect(d['trial_id'])
        rows.append({'trial': d['trial_id'], 'source': diag['task'], 'mode': diag['mode'],
                     'runtime_ok': d.get('runtime') == leader['trial_runtime']})
    modes = {r['mode'] for r in rows}
    tasks = {r['source'] for r in rows}
    return {'leader_adapter': leader['adapter_id'], 'trials': rows, 'modes': sorted(modes),
            'distinct_tasks': len(tasks),
            'usable_for_build': len(tasks) >= 2 and len(modes) == 1}


def measure(bank, layer):
    """Per-record measured (x, b, v, protected) in float64, grouped by source task."""
    import evolution
    label = f'L{layer}'
    out = []
    for d in bank:
        x, b = evolution.snapshot(d, 'source', label)
        _, v = evolution.snapshot(d, 'donor', label)
        u, out_y = evolution.snapshot(d, 'protected', label)
        out.append({'task': d['source_id'], 'x': np.asarray(x, dtype=np.float64),
                    'b': np.asarray(b, dtype=np.float64), 'v': np.asarray(v, dtype=np.float64),
                    'out': np.asarray(out_y,dtype=float), 'u': np.asarray(u, dtype=np.float64)})
    return out


def matched(left, right, seed):
    rnd = M.random_direction(right.shape, seed)
    norm = M.frobenius(left, rnd)
    if not norm:
        raise ValueError("Degenerate control")
    return rnd * (M.frobenius(left, right) / norm)


def fold_scores(bank, records, layer, rank, rate, method, seed):
    import evolution
    rows = []
    for task in sorted({r['task'] for r in records}):
        train = [d for d in bank if d['source_id'] != task]
        if len(train) < max(2,rank):
            raise ValueError("Need more independent tasks for this rank")
        fit = lambda **kw: evolution.factors(train,layer,rank,rate,seed,method,**kw)
        left,right = fit()
        controls = []
        for k in range(seed,seed+3):
            order = np.random.default_rng(k).permutation(len(train))
            if np.array_equal(order,np.arange(len(train))):
                order = np.roll(order,1)
            controls.append((matched(left,right,k),fit(target_order=order)))
        for rec in records:
            if rec['task'] != task:
                continue
            x,b,v = rec['x'],rec['b'],rec['v']
            y = v-b
            delta = M.apply(x,left,right)
            r,err,_ = M.residual(delta,y)
            if np.linalg.norm(y) <= np.finfo(float).eps * max(np.linalg.norm(v), np.linalg.norm(b)):
                r = None
            if r is not None and not np.isclose(r,M.cross_residual(b,v,delta)[0],rtol=1e-8,atol=1e-10):
                raise ValueError("Unstable residual")
            guard = M.apply(rec['u'],left,right)
            protected,absolute,_ = M.protected_change(rec['out'],guard)
            row = dict(task=task,residual=r,abs_error=err,protected=protected,
                       protected_abs=absolute, movement=float(np.linalg.norm(delta)),
                       random=[],shuffled=[])
            if r is not None:
                for rnd,(sl,sr) in controls:
                    row['random'].append(M.residual(M.apply(x,left,rnd),y)[0])
                    row['shuffled'].append(M.residual(M.apply(x,sl,sr),y)[0])
            rows.append(row)
    valid = [v for v in rows if v['residual'] is not None]
    def per_task(field):
        return [float(np.mean([v[field] for v in valid if v['task']==t]))
                for t in sorted({v['task'] for v in valid})]
    def mean(field):
        return float(np.mean(per_task(field))) if valid else None
    return dict(loo_mean=mean('residual'),loo_spread=float(np.std(per_task('residual'))) if valid else None,
                zero_reference=1., random_control_mean=mean('random'),shuffle_control_mean=mean('shuffled'),
                folds=len(per_task('residual')),degenerate_count=len(rows)-len(valid),fold_details=rows)


def evolution_factors(bank, layer, rank, rate, method, seed):
    import evolution
    left, right = evolution.factors(bank, layer, rank, rate, seed, method)
    return np.asarray(left, dtype=np.float64), np.asarray(right, dtype=np.float64)


def build(trials, layers, ranks, rates, methods, seed=7):
    import integrity_check
    integrity_check.verify()
    leader, bank = load_bank(trials)
    tasks = sorted({d['source_id'] for d in bank})
    ranked = []
    for layer in layers:
        records = measure(bank, layer)
        for rank in ranks:
            for rate in rates:
                for method in methods:
                    left, right = evolution_factors(bank, layer, rank, rate, method, seed)
                    delta_full = M.apply(records[0]['x'], left, right)
                    y0 = records[0]['v'] - records[0]['b']
                    resid, abs_err, degenerate = M.residual(delta_full, y0)
                    cross, _, _ = M.cross_residual(records[0]['b'], records[0]['v'], delta_full)
                    fold = fold_scores(bank, records, layer, rank, rate, method, seed)
                    rows = fold['fold_details']
                    moved_target = float(np.mean([row['movement'] for row in rows]))
                    prot_rel = max(row['protected'] for row in rows) if all(
                        row['protected'] is not None for row in rows) else None
                    moved_protected = prot_rel
                    preserve = prot_rel is not None and prot_rel < 1e-3 and moved_target > 0
                    eligible = (preserve and not fold['degenerate_count'] and fold['folds'] >= 3
                        and fold['loo_mean'] + fold['loo_spread'] < min(1.,fold['random_control_mean'],
                                                                         fold['shuffle_control_mean']))
                    ranked.append({'layer': layer, 'rank': rank, 'rate': rate, 'method': method,
                                   'frobenius': round(M.frobenius(left, right), 6),
                                   'train_residual_first_record': resid, 'degenerate_target': degenerate,
                                   'cross_check_first_record': cross,
                                   'moved_target': moved_target, 'moved_protected': moved_protected,
                                   'preserve_ok': preserve, 'eligible': eligible,
                                   'protected_relative_change': prot_rel, **fold})
    preserved = [r for r in ranked if r['eligible']]
    preserved.sort(key=lambda r: -r['moved_target'])
    usable = [r for r in ranked if r['eligible']]
    best = sorted(usable, key=lambda r: r['loo_mean'])
    return {'leader_adapter': leader['adapter_id'], 'runtime': leader['trial_runtime'],
            'tasks': tasks, 'trial_ids': trials, 'candidates': ranked,
            'ranking': [{'layer': r['layer'], 'rank': r['rank'], 'method': r['method'], 'rate': r['rate'],
                         'loo_mean': r['loo_mean'], 'random_control': r['random_control_mean'],
                         'shuffle_control': r['shuffle_control_mean'], 'frobenius': r['frobenius'],
                         'moved_target': r['moved_target'], 'moved_protected': r['moved_protected'],
                         'preserve_ok': r['preserve_ok']}
                        for r in best[:5]],
            'preserved': [{'layer': r['layer'], 'rank': r['rank'], 'method': r['method'], 'rate': r['rate'],
                           'moved_target': r['moved_target'], 'moved_protected': r['moved_protected']}
                          for r in preserved[:5]],
            'selection_rule': 'a candidate is only interesting if loo_mean beats BOTH controls by more '
                              'than the fold spread; ranking on thousandths over few tasks is not evidence',
            'note': 'no editor mutation; packaging only through pack_factored_adapter'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('cmd', choices=['audit', 'build'])
    p.add_argument('--trials', required=True)
    p.add_argument('--layers', default='23,27,31')
    p.add_argument('--ranks', default='1')
    p.add_argument('--rates', default='0.1')
    p.add_argument('--methods', default='ridge')
    p.add_argument('--seed', type=int, default=7)
    p.add_argument('--out', default='')
    p.add_argument('--emit', default='')
    args = p.parse_args()
    trials = [t for t in args.trials.split(',') if t]
    layers = [int(x) for x in args.layers.split(',')]
    ranks = [int(x) for x in args.ranks.split(',')]
    rates = [float(x) for x in args.rates.split(',')]
    methods = [m for m in args.methods.split(',')]
    result = audit(trials) if args.cmd == 'audit' else build(trials, layers, ranks, rates, methods, args.seed)
    text = json.dumps(result, allow_nan=False, indent=1, ensure_ascii=False)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding='utf-8')
    if args.cmd == 'build' and args.emit and not result.get('ranking'):
        raise SystemExit("No eligible edit. No file written. Do not reuse stale proposals.")
    if args.cmd == 'build' and args.emit and result.get('ranking'):
        top = result['ranking'][0]
        import evolution
        _, bank = load_bank(trials)
        left, right = evolution_factors(bank, top['layer'], top['rank'], top['rate'], top['method'], args.seed)
        proposal = {'tensor': f"blk.{top['layer']}.attn_output.weight", 'rank': top['rank'],
                    'lefts': [list(map(float, r)) for r in np.atleast_2d(left)],
                    'rights': [list(map(float, r)) for r in np.atleast_2d(right)]}
        Path(args.emit).write_text(json.dumps(proposal), encoding='utf-8')
        print('emitted', args.emit, top['layer'], 'loo', top['loo_mean'], 'control', top['random_control'])


if __name__ == '__main__':
    main()