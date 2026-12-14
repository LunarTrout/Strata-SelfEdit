import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for side in ("base", "candidate"):
    p = ROOT / "trials/58752d380896d4fda6203560" / f"dyck_languages-0.{side}.json"
    d = json.load(open(p, encoding="utf-8-sig"))
    c = d.get("content") or ""
    print("==", side, "len", len(c), "truncated", d.get("truncated"),
          "finish", d.get("finish"), "tok", (d.get("usage") or {}).get("completion_tokens"))
    print(repr(c[-260:]))