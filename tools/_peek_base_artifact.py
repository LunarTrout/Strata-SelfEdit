import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "trials/7c135e22550269888ca929ee/tb-rare-mineral.base.json"
print("exists:", p.exists(), "size:", p.stat().st_size if p.exists() else 0)
d = json.load(open(p, encoding="utf-8-sig"))
print("keys:", list(d.keys())[:20])
for k, v in d.items():
    if isinstance(v, (list, dict)):
        print(k, type(v).__name__, len(v))
    else:
        print(k, "=", str(v)[:80])