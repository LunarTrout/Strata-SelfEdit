import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "trials/7c135e22550269888ca929ee/tb-rare-mineral.base.json"
d = json.load(open(p, encoding="utf-8-sig"))
for key in ("trajectory", "steps", "files", "params"):
    v = d.get(key)
    print("==", key, type(v).__name__, (len(v) if hasattr(v, "__len__") else ""))
    s = json.dumps(v)[:400]
    print(s)
txt = json.dumps(d)
for probe in ("token", "prompt_tokens", "input_ids", "logits"):
    print(probe, "present:", probe in txt)