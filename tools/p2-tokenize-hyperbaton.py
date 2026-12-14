"""Encode bench hyperbaton-0 prompt to token IDs using the existing runtime tokenizer (CPU only)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, r"C:\Users\epicc\Desktop\StrataPortable\Strata\runtime\bin\tools")
import strata_tokenizer as ST

tpath = Path(r"C:\Users\epicc\Desktop\StrataPortable\models\qwen4\pack-swift-gsq-rco-iq3xxs\tokenizer")
vocab = json.loads((tpath / "vocab.json").read_text(encoding="utf-8"))
tokens = [None] * len(vocab)
for t, i in vocab.items():
    tokens[i] = t
merges = (tpath / "merges.txt").read_text(encoding="utf-8").split("\n")
types = json.loads((tpath / "token_type.json").read_text())
tcfg = {}
try:
    tcfg = json.loads((tpath / "tokenizer.json").read_text(encoding="utf-8"))
except OSError:
    pass
tok = ST.Tokenizer(tokens, merges, types, tcfg.get("pre") or "qwen35", tcfg.get("special_ids") or None)

data = json.loads((ROOT / "bench" / "bbeh23.json").read_text(encoding="utf-8"))
case = next(c for c in data["cases"] if c["id"] == "hyperbaton-0")
ids = tok.encode(case["input"], parse_special=False)
out = ROOT / "t-hyperbaton.tokens"
out.write_text(",".join(map(str, ids)), encoding="ascii")
print("tokens:", len(ids), "->", out)