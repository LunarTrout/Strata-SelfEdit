import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = ROOT / "trials/1f0b2afdcea4fdc716b9f535"
print("exists:", d.exists())
if d.exists():
    for f in sorted(d.iterdir()):
        print(f.name, f.stat().st_size)
    for side in ("base", "candidate"):
        p = d / f"boolean_expressions-0.{side}.json"
        if not p.exists():
            continue
        j = json.load(open(p, encoding="utf-8-sig"))
        c = j.get("content") or ""
        print("==", side, "len", len(c), "finish", j.get("finish"), "trunc", j.get("truncated"), "tok", (j.get("usage") or {}).get("completion_tokens"))
        print(repr(c[-240:]))