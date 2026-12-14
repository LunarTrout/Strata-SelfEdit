import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/b5ba8a79c6f334458d528252"
print("exists:", d.exists())
if d.exists():
    for f in sorted(d.iterdir()):
        print(f.name, f.stat().st_size)
    for side in ("linguini-0", "object_counting-0", "boolean_expressions-0"):
        p = d / f"{side}.base.json"
        if not p.exists():
            continue
        j = json.load(open(p, encoding="utf-8-sig"))
        c = j.get("content") or ""
        print("==", side, "len", len(c), "finish", j.get("finish"), "trunc", j.get("truncated"))
        print(repr(c[-160:]))