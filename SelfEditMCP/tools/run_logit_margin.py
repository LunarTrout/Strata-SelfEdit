"""Read stored logits of a diagnostic run: top tokens and Yes/No-style margins (no engine use)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, 'tools')
from mk_tokens import load_tokenizer
PACK = Path(__file__).resolve().parents[2] / 'models' / 'qwen4' / 'pack-swift-gsq-rco-iq3xxs' / 'tokenizer'
tok = load_tokenizer(PACK)
d = Path(sys.argv[1])
for f in sorted(d.glob('*.logits')):
    z = np.fromfile(f, dtype=np.float32)
    n = z.size // 2 if z.size % 2 == 0 else None
    print(f.name, 'size', z.size)
    top = np.argsort(z)[::-1][:5]
    print('  top', [(int(t), tok.decode([int(t)])[:12], round(float(z[t]), 3)) for t in top])
