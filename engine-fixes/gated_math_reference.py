"""CPU reference for Strata-SelfEdit v2. NumPy only; NOT a GPU implementation.
All rows are examples; lefts=(rank, out), rights=(rank, in).
The live integration must validate provenance, group splits and artifact identity.
"""
from __future__ import annotations
import math
import numpy as np

EPS = 1e-12
MODES = {'always': 0, 'relu_cos': 1, 'step': 2}


def matrix(a, name, width=None, allow_empty=False):
    a = np.asarray(a, dtype=np.float64)
    if a.ndim != 2 or (not allow_empty and not len(a)) or not a.shape[1]:
        raise ValueError(f'{name}: expected nonempty 2D array')
    if width is not None and a.shape[1] != width:
        raise ValueError(f'{name}: wrong width')
    if not np.isfinite(a).all():
        raise ValueError(f'{name}: nonfinite')
    return a


def unit_rows(x):
    x = matrix(x, 'x')
    n = np.linalg.norm(x, axis=1, keepdims=True)
    return np.divide(x, n, out=np.zeros_like(x), where=n > EPS), n[:, 0]


def fit_detector(x_err, x_safe, reg=0.1):
    """Regularized two-class Fisher direction in cosine feature space; no intercept at runtime.
    reg is an absolute positive diagonal penalty in normalized-input coordinates.
    Threshold is fitted separately, on calibration tasks only.
    """
    e, en = unit_rows(x_err)
    s, sn = unit_rows(x_safe)
    if e.shape[1] != s.shape[1] or min(len(e), len(s)) < 2 or min(en.min(), sn.min()) <= EPS:
        raise ValueError('detector: need >=2 nonzero rows per class, same width')
    if not math.isfinite(reg) or reg <= 0:
        raise ValueError('reg must be positive')
    d = e.mean(0) - s.mean(0)
    z = np.vstack([e-e.mean(0), s-s.mean(0)]) / math.sqrt(len(e)+len(s)-2)
    # Woodbury: (reg I + Z.T Z)^-1 d, without forming a d x d inverse.
    g = (d - z.T @ np.linalg.solve(z @ z.T + reg*np.eye(len(z)), z @ d)) / reg
    norm = np.linalg.norm(g)
    if norm <= EPS or not np.isfinite(norm):
        raise ValueError('no detector signal')
    return g / norm


def scores(x, gates):
    u, n = unit_rows(x)
    g = matrix(gates, 'gates', u.shape[1])
    if not np.allclose(np.linalg.norm(g, axis=1), 1.0, rtol=2e-6, atol=2e-6):
        raise ValueError('gates must be unit vectors (not silently normalized during prediction)')
    return np.clip(u @ g.T, -1.0, 1.0), n


def gate_values(x, gates, thresholds, mode, rank):
    x = matrix(x, 'x')
    if mode not in MODES or type(rank) is not int or rank < 1:
        raise ValueError('mode/rank')
    if mode == 'always':
        return np.ones((len(x), rank))
    c, n = scores(x, gates)
    t = np.asarray(thresholds, dtype=np.float64)
    if c.shape[1] != rank or t.shape != (rank,) or not np.isfinite(t).all() or np.any(np.abs(t)>1):
        raise ValueError('threshold/rank')
    w = (c > t).astype(np.float64) if mode == 'step' else np.maximum(0., c-t)
    w[n <= EPS] = 0.
    return w


def calibrate_threshold(x_safe_cal, g, fpr=0.005):
    """Smallest observed threshold with empirical FPR <= fpr, strict score > tau.
    This is calibration, NOT an independent bound on future false activations.
    """
    if not 0 <= fpr < 1:
        raise ValueError('fpr')
    # Calibrate on the exact detector representation serialized by the packer.
    c, n = scores(x_safe_cal, np.asarray(g, dtype='<f4')[None, :])
    c = np.sort(c[n > EPS, 0])
    if not len(c):
        raise ValueError('no nonzero calibration rows')
    allowed = math.floor(fpr*len(c))
    cutoff = float(c[len(c)-allowed-1])
    tau = np.float32(cutoff)
    if float(tau) < cutoff:
        tau = np.nextafter(tau, np.float32(np.inf))
    # Margin is calibrated separately on real CPU/GPU score drift.
    return min(1., float(tau))


def auc_binary(pos, neg):
    """Tie-aware AUC via ranks, no quadratic matrix allocation."""
    p, q = np.asarray(pos, float).ravel(), np.asarray(neg, float).ravel()
    if not len(p) or not len(q) or not np.isfinite(p).all() or not np.isfinite(q).all():
        raise ValueError('empty/nonfinite scores')
    q = np.sort(q)
    lo = np.searchsorted(q, p, side='left')
    hi = np.searchsorted(q, p, side='right')
    return float(np.sum((lo+hi)/2)/(len(p)*len(q)))


def detector_report(x_err_test, x_safe_test, g, tau):
    g = np.asarray(g,dtype='<f4')
    tau = float(np.float32(tau))
    c_e, _ = scores(x_err_test, g[None,:])
    c_s, _ = scores(x_safe_test, np.asarray(g)[None,:])
    e = gate_values(x_err_test, np.asarray(g)[None,:], [tau], 'step', 1)[:,0]
    s = gate_values(x_safe_test, np.asarray(g)[None,:], [tau], 'step', 1)[:,0]
    n, fp = len(s), int(np.count_nonzero(s))
    return dict(tpr=float(e.mean()), fpr=float(s.mean()), false_positives=fp,
                n_safe=n, n_err=len(e), auc=auc_binary(c_e, c_s),
                # Exact one-sided 95% upper bound only for zero events and IID trials.
                zero_fp_iid_upper_95=(1-0.05**(1/n)) if fp == 0 else None)


def router_row_basis(router, out_dim, rtol=1e-10):
    """Rows of R span constrained output directions; no d x d projector."""
    r = matrix(router, 'router', out_dim)
    _, s, vt = np.linalg.svd(r, full_matrices=False)
    return vt[s > (s[0]*rtol if s.size else 0)].T


def project_rows(a, basis):
    return a if basis is None else a - (a @ basis) @ basis.T


def rel_error(pred, wanted):
    den = np.linalg.norm(wanted)
    if den <= EPS:
        raise ValueError('no measurable target')
    return float(np.linalg.norm(pred-wanted)/den)


def fit_factors(x, delta, protected=None, *, rank=1, ridge=0.1, protection=10.,
                gate=None, tau=None, mode='always', router=None, sample_weights=None,
                protected_weights=None, rank_method='reduced_ridge'):
    """Fit a protected rank-constrained ridge operator in sample space.
    For gated fitting, all factors share one detector in this reference implementation.
    Objective: ||diag(sqrt(w))(gamma X B A - D)||_F^2 +
               protection ||diag(sqrt(v)) gamma_safe P B A||_F^2 + ridge ||BA||_F^2.
    Ridge is absolute (not trace-scaled). Norm preservation is nonlinear, evaluated separately.
    reduced_ridge solves the rank-constrained objective; operator_svd truncates the full operator.
    Both use the same data/weights/gate and record the actual packed objective.
    """
    x = matrix(x, 'x')
    d = matrix(delta, 'delta')
    if len(x) != len(d) or not np.linalg.norm(d)>EPS:
        raise ValueError('missing/misaligned target rows')
    p = np.empty((0,x.shape[1])) if protected is None else matrix(protected,'protected',x.shape[1],True)
    if type(rank) is not int or not 1 <= rank <= 64 or not math.isfinite(ridge) or ridge <= 0 or not math.isfinite(protection) or protection < 0:
        raise ValueError('invalid rank/regularization')
    if mode != 'always' and (gate is None or tau is None):
        raise ValueError('missing detector')
    if mode != 'always':
        gate = np.asarray(gate,dtype='<f4').astype(np.float64)
        tau = float(np.float32(tau))
    def weights(a,n):
        w = np.ones(n) if a is None else np.asarray(a, dtype=np.float64)
        if w.shape != (n,) or not np.isfinite(w).all() or np.any(w <= 0):
            raise ValueError('invalid sample weights')
        return w
    def design(a):
        if not len(a) or mode == 'always':
            return a.copy()
        return a * gate_values(a,np.asarray(gate)[None,:],[tau],mode,1)
    z0, zp = design(x), design(p)
    q = None if router is None else router_row_basis(router,d.shape[1])
    dp = project_rows(d,q)
    if np.linalg.norm(dp)<=EPS:
        raise ValueError('router constraint removes target')
    wx = np.sqrt(weights(sample_weights,len(x)))[:,None]
    wp = np.sqrt(protection*weights(protected_weights,len(p)))[:,None]
    z = np.vstack([wx*z0,wp*zp])
    target = np.vstack([wx*dp,np.zeros((len(p),d.shape[1]))])
    # T = DeltaW.T = Z.T C, C=(ZZ.T + lambda I)^-1 target
    c = np.linalg.solve(z@z.T + ridge*np.eye(len(z)),target)
    if rank_method == 'reduced_ridge':
        # If Z=Uz diag(sz) Vz.T, minimization in the ridge metric is
        # min_rank ||K - diag(sz/sqrt(sz**2+lambda)) Uz.T H||_F^2,
        # where T=Vz diag(1/sqrt(sz**2+lambda)) K. Eckart-Young is exact here.
        uz, sz, vz = np.linalg.svd(z, full_matrices=False)
        den = np.sqrt(sz**2 + ridge)
        weighted = (sz/den)[:, None] * (uz.T @ target)
        u,s,vt = np.linalg.svd(weighted, full_matrices=False)
        if not s.size or s[0]<=EPS:
            raise ValueError('operator has no nonzero singular value')
        r = min(rank,int(np.count_nonzero(s>s[0]*1e-10)))
        right = (vz.T @ (u[:,:r]/den[:,None])).T
        left = s[:r,None]*vt[:r]
    elif rank_method == 'operator_svd':
        # Ordinary Frobenius compression of T_full, not a rank-constrained ridge optimum.
        qz, rz = np.linalg.qr(z.T,mode='reduced')
        qc, rc = np.linalg.qr(c.T,mode='reduced')
        u,s,vt = np.linalg.svd(rz@rc.T,full_matrices=False)
        if not s.size or s[0]<=EPS:
            raise ValueError('operator has no nonzero singular value')
        r = min(rank,int(np.count_nonzero(s>s[0]*1e-10)))
        right = (qz @ u[:,:r]).T
        left = ((qc @ vt[:r].T) * s[:r]).T
    else:
        raise ValueError('unknown rank_method')
    # Evaluate the representation that the runtime actually receives (little-endian FP32).
    left = np.asarray(left,dtype='<f4'); right=np.asarray(right,dtype='<f4')
    if not np.isfinite(left).all() or not np.isfinite(right).all():
        raise ValueError('FP32 overflow')
    l, b = left.astype(float), right.astype(float)
    pred = (z0 @ b.T) @ l
    guard = (zp @ b.T) @ l
    full_pred = (z0 @ z.T) @ c
    # ||L.T B||_F without materializing full operator.
    frob = math.sqrt(max(0.,float(np.sum((l@l.T)*(b@b.T)))))
    report = dict(rank=r,rank_method=rank_method,full_fit_error_projected=rel_error(full_pred,dp),
                  packed_rank_fit_error_projected=rel_error(pred,dp),
                  packed_rank_fit_error_original=rel_error(pred,d),
                  projected_target_energy_ratio=float(np.linalg.norm(dp)/np.linalg.norm(d)),
                  protected_shift_rms=float(np.sqrt(np.mean(np.sum(guard**2,axis=1)))) if len(p) else None,
                  operator_frobenius=frob,
                  packed_objective=float(np.sum(((z@b.T)@l-target)**2)+ridge*frob*frob),
                  decomposition_singular_values=s[:r].tolist())
    if router is not None:
        rr = np.asarray(router,dtype=float)
        report['router_null_rel']=float(np.linalg.norm(rr@l.T)/max(np.linalg.norm(rr)*np.linalg.norm(l),EPS))
    out=dict(lefts=left.tolist(),rights=right.tolist(),rank=r,gate_mode=mode,report=report)
    if mode!='always':
        out.update(gate=np.repeat(np.asarray(gate,dtype='<f4')[None,:],r,axis=0).tolist(),
                   thresholds=[float(np.float32(tau))]*r)
    return out


def apply_reference(x,y,proposal):
    """Semantic oracle: float64 arithmetic; output fp32; no writes to inactive rows.
    For preserve_norm, degenerate zero original/edited norm falls back to original.
    Never use this as a substitute for CUDA acceptance.
    """
    x=matrix(x,'x'); raw=np.asarray(y,dtype='<f4'); y=matrix(raw,'y')
    if len(x)!=len(y): raise ValueError('row mismatch')
    l=matrix(proposal['lefts'],'lefts',y.shape[1]); b=matrix(proposal['rights'],'rights',x.shape[1])
    if len(l)!=len(b) or len(l)!=proposal['rank']: raise ValueError('rank mismatch')
    g=gate_values(x,proposal.get('gate'),proposal.get('thresholds'),proposal.get('gate_mode','always'),len(l))
    w=g*(x@b.T)
    if not np.isfinite(w).all(): raise ValueError('nonfinite weight')
    out=raw.copy()
    for i in np.flatnonzero(np.any(w!=0,axis=1)):
        edited=y[i]+w[i]@l
        if proposal.get('preserve_norm',False):
            before,after=np.linalg.norm(y[i]),np.linalg.norm(edited)
            if before<=EPS or after<=EPS: continue
            edited*=before/after
        if not np.isfinite(edited).all() or np.any(np.abs(edited)>np.finfo(np.float32).max):
            raise ValueError('nonfinite edit')
        out[i]=edited.astype('<f4')
    return out


def group_weights(groups):
    """Equal total weight per source task, mean weight one."""
    groups=np.asarray(groups)
    if groups.ndim!=1 or not len(groups): raise ValueError('groups')
    _, inv, counts=np.unique(groups,return_inverse=True,return_counts=True)
    return len(groups)/(len(counts)*counts[inv])


def grouped_linear_preflight(x, d, groups, protected=None, protected_groups=None, *, rank=1,
                             ridge=.1, protection=10., router=None, null_repeats=32, seed=17):
    """Reference task-held-out preflight for UNCONDITIONAL linear factors only.
    For gated mode nest detector/calibration inside each outer split; see spec.
    Shuffled control permutes whole equal-size training task blocks (matched event ordering).
    Random control rotates both row-factor spaces at fixed singular spectrum/Frobenius norm.
    No held-out targets are shuffled or used in fit. Reports squared-error ratio, not root error.
    """
    x=matrix(x,'x'); d=matrix(d,'delta'); groups=np.asarray(groups)
    if len(x)!=len(d) or groups.shape!=(len(x),) or len(np.unique(groups))<4:
        raise ValueError('need >=4 distinct source tasks')
    if type(null_repeats) is not int or null_repeats<1: raise ValueError('null_repeats')
    p=np.empty((0,x.shape[1])) if protected is None else matrix(protected,'protected',x.shape[1],True)
    pg=np.asarray([]) if protected_groups is None else np.asarray(protected_groups)
    if pg.shape!=(len(p),): raise ValueError('protected groups required')
    rng=np.random.default_rng(seed); accum=[]
    for gid in np.unique(groups):
        train=groups!=gid; test=~train; pp=p[pg!=gid]
        xt,dt=x[train],d[train]; gt=groups[train]; xv,dv=x[test],d[test]
        rows=[np.flatnonzero(gt==g) for g in np.unique(gt)]
        if len(set(map(len,rows)))!=1:
            raise ValueError('shuffled task blocks need equal, aligned event counts; prebalance upstream')
        kw=dict(rank=rank,ridge=ridge,protection=protection,router=router,
                sample_weights=group_weights(gt),protected_weights=group_weights(pg[pg!=gid]) if len(pp) else None)
        f=fit_factors(xt,dt,pp,**kw)
        a,b=np.asarray(f['lefts']),np.asarray(f['rights']); pred=(xv@b.T)@a
        scale=float(np.sum(dv**2))
        if scale<=EPS: raise ValueError('zero test target')
        _,ra=np.linalg.qr(a.T,mode='reduced'); _,rb=np.linalg.qr(b.T,mode='reduced')
        sv=np.linalg.svd(ra@rb.T,compute_uv=False)[:len(a)]
        randoms=[]; shuffled=[]
        qb=None if router is None else router_row_basis(router,d.shape[1])
        for _ in range(null_repeats):
            ar=project_rows(rng.normal(size=a.shape),qb).T
            al,tri=np.linalg.qr(ar,mode='reduced')
            if np.count_nonzero(np.abs(np.diag(tri))>EPS)<len(a): raise ValueError('random null rank too small')
            br,_=np.linalg.qr(rng.normal(size=b.shape).T,mode='reduced')
            randoms.append(float(np.sum(((xv@br)@(al*sv).T-dv)**2))/scale)
            # Nonidentity, whole-task permutation on training labels only.
            perm=rng.permutation(len(rows))
            while np.array_equal(perm,np.arange(len(rows))): perm=rng.permutation(len(rows))
            ds=dt.copy()
            for i,j in enumerate(perm): ds[rows[i]]=dt[rows[j]]
            ff=fit_factors(xt,ds,pp,**kw)
            sh=(xv@np.asarray(ff['rights']).T)@np.asarray(ff['lefts'])
            shuffled.append(float(np.sum((sh-dv)**2))/scale)
        accum.append(dict(group=str(gid),real=float(np.sum((pred-dv)**2))/scale,
                          random=randoms,shuffled=shuffled))
    real=float(np.mean([r['real'] for r in accum]))
    random=np.mean([r['random'] for r in accum],axis=0); shuf=np.mean([r['shuffled'] for r in accum],axis=0)
    return dict(groups=len(accum),real_mse_ratio=real,zero_mse_ratio=1.,
                random_mse_ratio=float(random.mean()),shuffled_mse_ratio=float(shuf.mean()),
                random_empirical_tail=(1+int(np.sum(random<=real)))/(len(random)+1),
                shuffled_empirical_tail=(1+int(np.sum(shuf<=real)))/(len(shuf)+1),folds=accum)
