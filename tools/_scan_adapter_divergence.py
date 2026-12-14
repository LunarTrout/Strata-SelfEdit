"""Compare hidden states across factored adapters on one task prefix; find pairs with large divergence."""
import json, struct, sys, uuid, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)

tokens = fl.read_tokens(ROOT / 'trials/tokens/g-transition-a.tokens')
print('n tokens', len(tokens))
# base logits as reference
base, _ = fl.logits_for(tokens)
print('base computed, len', len(base))