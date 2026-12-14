import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / 'Strata/runtime/bin/tools'))
from strata_tokenizer import Tokenizer

tok = Tokenizer.from_gguf(str(ROOT.parent / 'models/qwen4/Qwen4-35B-A3B-trunk40.gguf'))
for name in ('pair17-fail', 'pair17-success'):
    ids = [int(v) for v in (ROOT / 'trials/tokens' / f'{name}.tokens').read_text().replace(',', ' ').split()]
    text = tok.decode(ids[:len(ids)-1]) if hasattr(tok, 'decode') else None
    print(name, 'ntok', len(ids), 'tail:', ascii(text[-200:]) if text else 'no-decode')