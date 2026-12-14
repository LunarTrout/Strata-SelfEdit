"""Cases with mixed pair-verdicts across trials = flip-prone (genuine pass+fail on same prompt)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
verd = {}
for p in ROOT.glob("trials/*/result.json"):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get("pairs", []):
        cid = pr.get("case")
        v = str(pr.get("verdict", "")).lower()
        verd.setdefault(cid, set()).add(v)
mixed = {c: sorted(vs) for c, vs in verd.items() if len(vs) > 1}
print("total cases:", len(verd), "mixed-verdict cases:", len(mixed))
for c, vs in sorted(mixed.items()):
    print(c, vs)