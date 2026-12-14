"""Executable invariants for the weight-edit pipeline, independent of proposal metadata."""
def verify():
    import numpy as np
    from tools import adapter_math as m
    from tools import adapter_builder as builder
    def check(ok, label):
        if not ok:
            raise ValueError("Numerical preflight: "+label)
    left=np.array([[1.,2.,-3.],[0.,3.,1.]])
    right=np.array([[2.,-1.,4.,5.],[3.,1.,0.,1.]])
    x=np.arange(4,dtype=float)
    dense=sum(np.outer(l,r) for l,r in zip(left,right))
    check(np.allclose(m.apply(x,left,right),dense@x),"orientation")
    rnd=builder.matched(left,right,17)
    check(np.isclose(np.linalg.norm(left.T@rnd),np.linalg.norm(dense)),"matched matrix norm")
    y=np.array([1.,0.])
    for delta,want in [(0*y,1),(y,0),(-y,2),(y[::-1],2**.5)]:
        check(np.isclose(m.residual(delta,y)[0],want),"residual")
        check(np.isclose(m.cross_residual(3+y,3+2*y,delta)[0],want),"offset")
    check(m.residual(y,0*y)[0] is None,"degenerate target")
    check(np.isclose(m.protected_change(4*y,y)[0],.25),"protected output")
    for bad in (np.array([np.nan,1.]),np.zeros((1,2))):
        try:
            m.residual(bad,y)
        except ValueError:
            continue
        raise ValueError("Numerical preflight: shape or NaN accepted")

if __name__=="__main__":
    verify()
    print("PASS numerical preflight")
