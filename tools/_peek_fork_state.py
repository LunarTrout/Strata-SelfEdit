import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/e754b4e11056f826385e891c"
for name in ("state.json", "pairs.partial.json"):
    p = d / name
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8-sig")
    print("==", name, len(txt))
    try:
        j = json.loads(txt)
    except Exception as e:
        print("parse fail:", e); print(txt[:600]); continue
    if isinstance(j, dict):
        for k, v in j.items():
            s = str(v)
            print(" ", k, "=", s[:200])
    else:
        print(str(j)[:800])