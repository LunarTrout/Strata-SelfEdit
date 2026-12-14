"""Independent reference for bbeh_boolean_expressions: translate each option to Python and evaluate.

Facts (capitals) are checked against ISO-style knowledge; the translator does not trust the model.
Usage: python tools/bool_expr_check.py <case_id> [suite]
"""
import sys, re, json, pathlib
sys.path.insert(0, ".")
import server

CAP = {
    "India": "New Delhi", "Nigeria": "Abuja", "Afghanistan": "Kabul", "Denmark": "Copenhagen",
    "Turkey": "Ankara", "Jordan": "Amman", "Colombia": "Bogota", "Iraq": "Baghdad",
    "Norway": "Oslo", "Canada": "Ottawa", "Australia": "Canberra", "Brazil": "Brasilia",
    "Switzerland": "Bern", "Morocco": "Rabat", "Pakistan": "Islamabad", "Myanmar": "Naypyidaw",
    "Vietnam": "Hanoi", "Kazakhstan": "Astana", "Bolivia": "Sucre", "Netherlands": "Amsterdam",
}

OPS = [("is greater than or equal to", ">="), ("is less than or equal to", "<="),
       ("is greater than", ">"), ("is less than", "<"), ("is not equal to", "!="),
       ("is equal to", "==")]

FACT = re.compile(r"The capital of (?:the )?([A-Z][a-z]+) is ([A-Z][a-z]+)\.")


def translate(expr):
    """Return (python_expr, facts) with capital statements replaced by True/False."""
    facts = []

    def sub(m):
        country, city = m.group(1), m.group(2)
        val = CAP.get(country) == city
        facts.append((country, city, val))
        return "True" if val else "False"

    py = FACT.sub(sub, expr)
    for src, dst in OPS:
        py = py.replace(src, dst)
    py = py.replace("True", "True").replace("False", "False")
    return py, facts


def options(text):
    out = {}
    for m in re.finditer(r"\(([A-J])\)\s*(.+?)(?=\n\([A-J]\)|\Z)", text, re.S):
        out[m.group(1)] = m.group(2).strip().replace("\n", " ")
    return out


def evaluate(case):
    opts = options(case["input"])
    table = {}
    for letter, expr in opts.items():
        py, facts = translate(expr)
        try:
            table[letter] = {"value": bool(eval(py, {"__builtins__": {}, "max": max, "min": min, "abs": abs}, {})), "expr": py, "facts": facts}
        except Exception as e:
            table[letter] = {"value": None, "error": f"{type(e).__name__}: {e}", "expr": py, "facts": facts}
    true_letters = [k for k, v in table.items() if v["value"] is True]
    return table, true_letters


if __name__ == "__main__":
    cid = sys.argv[1] if len(sys.argv) > 1 else "boolean_expressions-0"
    suite = sys.argv[2] if len(sys.argv) > 2 else "fail3"
    case = json.loads((server.BENCH_ROOT / f"{suite}.json").read_text(encoding="utf-8"))
    case = [c for c in case["cases"] if c["id"] == cid][0]
    table, true_letters = evaluate(case)
    for k in sorted(table):
        v = table[k]
        print(f"({k}) = {v['value']}" + (f"  ERROR {v['error']}" if v.get("error") else ""))
    print("true options:", true_letters, "| declared target:", case["target"])
    ok = len(true_letters) == 1 and f"({true_letters[0]})" == case["target"]
    print("reference reproduces target:", ok)
    json.dump({"case": cid, "target": case["target"], "true": true_letters, "ok": ok,
               "table": {k: {kk: vv for kk, vv in v.items() if kk != "expr"} for k, v in table.items()}},
              open(f"trials/harness/bool-{cid}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
