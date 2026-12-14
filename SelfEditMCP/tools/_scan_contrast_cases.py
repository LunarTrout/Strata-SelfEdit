"""Cases with explicit win AND loss/both_failed = matched contrastable pairs (correct vs incorrect output)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
bycase = {}
for p in ROOT.glob("trials/*/result.json"):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get("pairs", []):
        cid = pr.get("case")
        v = str(pr.get("verdict", "")).lower()
        bycase.setdefault(cid, {"win": 0, "loss": 0, "bf": 0, "tie": 0})
        if v == "win": bycase[cid]["win"] += 1
        elif v == "loss": bycase[cid]["loss"] += 1
        elif v == "both_failed": bycase[cid]["bf"] += 1
        elif v == "tie": bycase[cid]["tie"] += 1
contrast = {c: d for c, d in bycase.items() if d["win"] >= 1 and (d["loss"] + d["bf"]) >= 1}
print("contrastable cases (win AND fail):", len(contrast))
for c, d in sorted(contrast.items(), key=lambda x: -(x[1]["win"])):
    print(c, d)