import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import contrast_cycle as c
import numpy as np
x=np.array([1.,0.])
p=[np.array([0.,1.])]
a=('a',x,x)
assert c.choose([a,('b',2*x,2*x)],p,4)['rank']==1
for bad in [a,('b',2*x,-x),('b',2*x,x*0)]:
    try:c.choose([a,bad],p,4)
    except ValueError:continue
    raise AssertionError(bad)
print('contrast checks passed')
