"""Average repeated prefills of one prefix; measure how mean-logit noise shrinks vs single-run."""
import numpy as np, sys, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)
tokens = fl.read_tokens(ROOT / 'trials/tokens/g-transition-a.tokens')
N = 5
runs = [np.array(fl.logits_for(tokens)[0]) for _ in range(N)]
single = np.linalg.norm(runs[0] - runs[1])
mean = np.mean(runs, axis=0)
resid = [np.linalg.norm(r - mean) for r in runs]
print('single-run diff', round(float(single), 2))
print('mean-residual norms', [round(float(x), 2) for x in resid])
print('mean noise reduction', round(float(single / np.mean(resid)), 2))