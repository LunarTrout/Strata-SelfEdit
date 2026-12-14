import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "trials/projection/02359fbe3af34a7eafab271385d5b188.proposal.json"
d = json.load(open(p, encoding="utf-8-sig"))
print("keys:", list(d.keys()))
for k, v in d.items():
    if isinstance(v, list):
        print(k, "len", len(v), "first type", type(v[0]).__name__, str(v[0])[:120])
    else:
        print(k, "=", str(v)[:160])