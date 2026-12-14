"""Build a screening suite from the cases the parent actually fails at max-thinking.

Base is cached per immutable case (input+target+max_tokens+model), so a suite that carries
byte-identical case dicts reuses the already measured parent for free: only the candidate
leg costs tokens here.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = json.loads((ROOT / "bench" / "bbeh-hard-mt.json").read_text(encoding="utf-8"))
want = ["word_sorting-1", "web_of_lies-1", "boolean_expressions-0"]
if len(sys.argv) > 1:
    want = sys.argv[1].split(",")
name = sys.argv[2] if len(sys.argv) > 2 else "fail3"
picked = [c for c in src["cases"] if c["id"] in want]
missing = [w for w in want if w not in {c["id"] for c in picked}]
if missing:
    raise SystemExit(f"missing cases: {missing}")
out = {"name": name, "note": "parent-fails subset of bbeh-hard-mt (cache-compatible, byte-identical cases)",
       "source": "bbeh-hard-mt.json", "cases": picked}
dest = ROOT / "bench" / (name + ".json")
dest.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {dest} cases={len(picked)}")
for c in picked:
    print(f"  {c['id']:24s} max_tokens={c['max_tokens']} target={c['target'][:30]!r}")
