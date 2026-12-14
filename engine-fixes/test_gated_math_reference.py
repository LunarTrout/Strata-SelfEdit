import unittest
import numpy as np
from gated_math_reference import *

class ReferenceTests(unittest.TestCase):
    def test_exact_closed_and_gate_differs_from_right(self):
        x=np.array([[0,1],[1,1],[-1,1],[0,0]],dtype=np.float16)
        y=np.array([[1.,-0.],[1,2],[3,4],[-0.,2]],dtype=np.float32)
        p=dict(rank=1,lefts=[[2,0]],rights=[[0,1]],gate=[[1,0]],thresholds=[0.1],gate_mode='step',preserve_norm=False)
        got=apply_reference(x,y,p)
        self.assertEqual(got[[0,2,3]].tobytes(),y[[0,2,3]].tobytes())
        np.testing.assert_array_equal(got[1],np.array([3,2],np.float32))
        p['gate_mode']='relu_cos'; p['preserve_norm']=True
        got=apply_reference(x,y,p)
        self.assertEqual(got[[0,2,3]].tobytes(),y[[0,2,3]].tobytes())
        want=np.array([1+2*(1/np.sqrt(2)-.1),2.]);want*=np.linalg.norm(y[1])/np.linalg.norm(want)
        np.testing.assert_allclose(got[1],want,rtol=1e-6,atol=1e-6)
        self.assertAlmostEqual(float(np.linalg.norm(got[1])),float(np.linalg.norm(y[1])),places=6)
    def test_norm_degenerate(self):
        p=dict(rank=1,lefts=[[-1,0]],rights=[[1,0]],gate_mode='always',preserve_norm=True)
        y=np.array([[1,0],[0,0]],np.float32)
        self.assertEqual(apply_reference([[1,0],[1,0]],y,p).tobytes(),y.tobytes())
    def test_ridge_dual_and_rank(self):
        rng=np.random.default_rng(42); x=rng.normal(size=(11,17)); d=rng.normal(size=(11,7)); p=rng.normal(size=(3,17)); lam=.3; beta=2
        f=fit_factors(x,d,p,rank=7,ridge=lam,protection=beta)
        actual=np.asarray(f['rights']).T@np.asarray(f['lefts'])
        expected=np.linalg.solve(x.T@x+beta*p.T@p+lam*np.eye(17),x.T@d)
        np.testing.assert_allclose(actual,expected,rtol=3e-6,atol=3e-7)
        f1=fit_factors(x,d,p,rank=1,ridge=lam,protection=beta)
        self.assertEqual(np.shape(f1['lefts']),(1,7));self.assertEqual(np.shape(f1['rights']),(1,17))
        want=rel_error((x@np.asarray(f1['rights']).T)@np.asarray(f1['lefts']),d)
        self.assertAlmostEqual(want,f1['report']['packed_rank_fit_error_original'],places=9)
        self.assertGreater(want,f1['report']['full_fit_error_projected'])
    def test_reduced_rank_objective(self):
        rng=np.random.default_rng(329)
        x=rng.normal(size=(13,9))*np.geomspace(.04,30,9); d=rng.normal(size=(13,6)); p=rng.normal(size=(4,9))
        lam=.7; beta=2.3
        f=fit_factors(x,d,p,rank=2,ridge=lam,protection=beta)
        ordinary=fit_factors(x,d,p,rank=2,ridge=lam,protection=beta,rank_method='operator_svd')
        z=np.vstack([x,np.sqrt(beta)*p]); h=np.vstack([d,np.zeros((len(p),d.shape[1]))])
        gram=z.T@z+lam*np.eye(x.shape[1]); ev,q=np.linalg.eigh(gram)
        gs=(q*np.sqrt(ev))@q.T; gis=(q/np.sqrt(ev))@q.T
        tfull=np.linalg.solve(gram,z.T@h)
        u,sv,vt=np.linalg.svd(gs@tfull,full_matrices=False)
        exact=gis@((u[:,:2]*sv[:2])@vt[:2]); actual=np.asarray(f['rights']).T@np.asarray(f['lefts'])
        np.testing.assert_allclose(actual,exact,rtol=3e-6,atol=3e-7)
        self.assertLessEqual(f['report']['packed_objective'],ordinary['report']['packed_objective']+1e-7)
        self.assertAlmostEqual(f['report']['packed_objective'],float(np.sum((z@actual-h)**2)+lam*np.sum(actual**2)),places=7)
    def test_detector_and_protection_router(self):
        rng=np.random.default_rng(7); e=rng.normal(size=(32,8));s=rng.normal(size=(32,8));e[:,0]+=6;s[:,0]-=6
        g=fit_detector(e[:16],s[:16]);tau=calibrate_threshold(s[16:24],g)
        report=detector_report(e[16:],s[24:],g,tau)
        self.assertEqual(report['tpr'],1);self.assertGreater(report['auc'],.99)
        r=np.array([[1.,0.,0.]]);d=np.stack([e[:,1],e[:,2],2*e[:,1]],axis=1)
        f=fit_factors(e,d,s,rank=2,ridge=.001,gate=g,tau=tau,mode='step',router=r)
        self.assertLess(f['report']['router_null_rel'],1e-7)
        self.assertEqual(np.shape(f['gate']),(2,8))
        self.assertLess(f['report']['packed_rank_fit_error_projected'],.001)
        self.assertLess(f['report']['packed_rank_fit_error_projected'],f['report']['packed_rank_fit_error_original'])
    def test_grouped_preflight(self):
        rng=np.random.default_rng(17);x=rng.normal(size=(24,4));d=x@np.array([[2,1],[-1,-.5],[1,.5],[3,1.5]])
        out=grouped_linear_preflight(x,d,np.repeat(np.arange(6),4),rank=1,ridge=.01,null_repeats=5)
        self.assertLess(out['real_mse_ratio'],.001)
        self.assertLess(out['real_mse_ratio'],min(out['random_mse_ratio'],out['shuffled_mse_ratio']))
    def test_validation(self):
        with self.assertRaises(ValueError): fit_factors([[1,2]],[[0,0]])
        with self.assertRaises(ValueError): gate_values([[1,2]],[[1,1]],[0],'step',1)
        with self.assertRaises(ValueError): gate_values([[1,2]],[[1,0]],[float('nan')],'step',1)

if __name__=='__main__': unittest.main()
