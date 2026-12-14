"""Average repeated captures of one adapter/position to reduce within-run noise; measure residual diff."""
import numpy as np, sys, uuid, struct, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)
# reuse capture via fast-loop diagnostic? capture_decode is MCP-only; instead measure logits repeatability
tokens = fl.read_tokens(ROOT / 'trials/tokens/g-transition-a.tokens')
runs = []
for _ in range(3):
    v, _ = fl.logits_for(tokens)
    runs.append(np.array(v))
d01 = np.linalg.norm(runs[0] - runs[1]); d02 = np.linalg.norm(runs[0] - runs[2])
print('logit within-run diff norms', round(float(d01), 4), round(float(d02), 4))