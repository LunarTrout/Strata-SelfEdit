"""Independent evaluator for bench boolean_expressions-0 options (no LLM). P2 localization aid."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "bench" / "bbeh23.json").read_text(encoding="utf-8"))
case = next(c for c in data["cases"] if c["id"] == "boolean_expressions-0")
text = case["input"]

def norm(s):
    s = s.replace("is less than or equal to", "<=").replace("is greater than", ">")
    s = s.replace("is less than", "<").replace("is greater than or equal to", ">=")
    return s

# split options: lines like "(A)" ... "(B)" ...
opts = {}
for m in re.finditer(r"\(([A-D])\)\s*(.*?)(?=\n\s*\([A-D]\)|\Z)", text, re.DOTALL):
    opts[m.group(1)] = norm(m.group(2))

for k in sorted(opts):
    expr = opts[k].strip()
    try:
        val = eval(expr, {"__builtins__": {}}, {"max": max, "min": min, "True": True, "False": False})
        print(k, "->", bool(val))
    except Exception as e:
        print(k, "EVAL ERROR", type(e).__name__, str(e)[:120])
print("oracle:", case.get("target"))