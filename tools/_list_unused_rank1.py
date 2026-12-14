import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

used = set()
for f in ROOT.glob("trials/*.json"):
    try:
        d = json.load(open(f, encoding="utf-8-sig"))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    if d.get("adapter_id"):
        used.add(d["adapter_id"])
    b = d.get("bundle")
    if isinstance(b, dict) and b.get("adapter_id"):
        used.add(b["adapter_id"])

cands = []
for f in sorted(ROOT.glob("adapters/*.json")):
    aid = f.stem
    if aid in used:
        continue
    d = json.load(open(f, encoding="utf-8-sig"))
    if d.get("format") == "strata.output-projection.rank1.v1":
        cands.append(aid)
print("unused rank1 adapters:", len(cands))
print(cands[:10])