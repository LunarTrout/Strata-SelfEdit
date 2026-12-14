"""Grade a circuit-diagnostic run's free continuations against the independent solution (CPU only)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, 'tools')
from mk_tokens import load_tokenizer
PACK = Path(__file__).resolve().parents[2] / 'models' / 'qwen4' / 'pack-swift-gsq-rco-iq3xxs' / 'tokenizer'
tok = load_tokenizer(PACK)
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
from logic_score import truth

d = Path(sys.argv[1])
case = int(sys.argv[2]) if len(sys.argv) > 2 else 17
target = truth(DATA[case]['input'])
for f in sorted(d.glob('*.logits')):
    z = np.fromfile(f, dtype=np.float32)
    txt = tok.decode([int(np.argmax(z))])
    print(f.name, 'top', ascii(txt[:40]))
print('target', target)