"""Derive a Max-Thinking variant of a bench suite with a raised per-case token budget.

The base/target/inputs stay byte-identical; only max_tokens grows, so the cache key
changes and the parent is re-measured under the larger budget instead of reusing a
truncated run.  A case only counts as "the model fails" after the reasoning had room
to finish.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = sys.argv[1] if len(sys.argv) > 1 else "bbeh-hard"
budget = int(sys.argv[2]) if len(sys.argv) > 2 else 4096

path = ROOT / "bench" / (src + ".json")
data = json.loads(path.read_text(encoding="utf-8"))
out = {"name": src + "-mt", "note": (data.get("note") or "") + f" | max_tokens raised to {budget} for Max Thinking",
       "source": src + ".json", "cases": []}
for case in data["cases"]:
    case = dict(case)
    case["max_tokens"] = budget
    case["source_max_tokens"] = (set(case) and None)
    case.pop("source_max_tokens")
    out["cases"].append(case)
dest = ROOT / "bench" / (src + "-mt.json")
dest.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {dest} cases={len(out['cases'])} max_tokens={budget}")
for c in out["cases"]:
    print(f"  {c['id']:22s} target={c['target'][:40]!r}")
