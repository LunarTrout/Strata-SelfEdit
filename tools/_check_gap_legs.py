import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/ea9fb12d420d339f2c1c0a92"
for side, gold in (("object_counting-0", "2301"), ("boolean_expressions-0", "(A)")):
    p = d / f"{side}.base.json"
    if not p.exists():
        print(side, "missing"); continue
    j = json.load(open(p, encoding="utf-8-sig"))
    c = j.get("content") or ""
    print("==", side, "len", len(c), "finish", j.get("finish"), "trunc", j.get("truncated"), "gold_present", gold in c)
    print(repr(c[-200:]))