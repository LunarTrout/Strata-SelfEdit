"""Convert captured <site>.input.u16 (float16 bits, dim 4096) to f32 so the fit tools accept them."""
import sys
from pathlib import Path
import numpy as np
src = Path(sys.argv[1])
u = np.fromfile(src, dtype=np.uint16)
f = u.view(np.float16).astype(np.float32)
out = src.with_name(src.stem.replace('.input', '.input') + '.f32') if False else src.with_suffix('.f32')
f.tofile(out)
print('wrote', out.name, f.shape, 'finite', bool(np.isfinite(f).all()), 'norm', round(float(np.linalg.norm(f)), 4))