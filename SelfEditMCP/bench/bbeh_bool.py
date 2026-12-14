"""Evaluate BBEH boolean-expression options with a real step-by-step trace.

The benchmark's options are natural-language boolean expressions: `not/and/or`,
comparisons written as "is greater than", max/min over integers, and capital facts.
This module rewrites an option into Python, evaluates it, and (optionally) prints
the AST nodes with their values so a donor trace carries actual steps.
"""
import ast
import json
import re
import sys
from pathlib import Path

CAPITALS = {
    "India": "New Delhi", "Nigeria": "Abuja", "Afghanistan": "Kabul", "Denmark": "Copenhagen",
    "Turkey": "Ankara", "Jordan": "Amman", "Colombia": "Bogota", "Iraq": "Baghdad",
    "Norway": "Oslo", "Canada": "Ottawa", "Gambia": "Banjul", "France": "Paris",
    "Germany": "Berlin", "Italy": "Rome", "Spain": "Madrid", "Russia": "Moscow",
    "China": "Beijing", "Japan": "Tokyo", "Brazil": "Brasilia", "Argentina": "Buenos Aires",
    "Egypt": "Cairo", "Greece": "Athens", "Portugal": "Lisbon", "Netherlands": "Amsterdam",
    "Belgium": "Brussels", "Sweden": "Stockholm", "Finland": "Helsinki", "Poland": "Warsaw",
    "Austria": "Vienna", "Switzerland": "Bern", "Ireland": "Dublin", "Mexico": "Mexico City",
    "Peru": "Lima", "Chile": "Santiago", "Kenya": "Nairobi", "Ethiopia": "Addis Ababa",
    "Morocco": "Rabat", "Algeria": "Algiers", "Iran": "Tehran", "Pakistan": "Islamabad",
    "Bangladesh": "Dhaka", "Thailand": "Bangkok", "Vietnam": "Hanoi", "Indonesia": "Jakarta",
    "Malaysia": "Kuala Lumpur", "Philippines": "Manila", "Australia": "Canberra",
    "New Zealand": "Wellington", "South Korea": "Seoul", "North Korea": "Pyongyang",
    "Mongolia": "Ulaanbaatar", "Nepal": "Kathmandu", "Sri Lanka": "Sri Jayawardenepura Kotte",
    "Myanmar": "Naypyidaw", "Cambodia": "Phnom Penh", "Laos": "Vientiane", "Cuba": "Havana",
    "Venezuela": "Caracas", "Ecuador": "Quito", "Bolivia": "Sucre", "Paraguay": "Asuncion",
    "Uruguay": "Montevideo", "Hungary": "Budapest", "Romania": "Bucharest",
    "Bulgaria": "Sofia", "Serbia": "Belgrade", "Croatia": "Zagreb", "Slovakia": "Bratislava",
    "Slovenia": "Ljubljana", "Czechia": "Prague", "Iceland": "Reykjavik", "Luxembourg": "Luxembourg",
    "Malta": "Valletta", "Cyprus": "Nicosia", "Estonia": "Tallinn", "Latvia": "Riga",
    "Lithuania": "Vilnius", "Belarus": "Minsk", "Ukraine": "Kyiv", "Georgia": "Tbilisi",
    "Armenia": "Yerevan", "Azerbaijan": "Baku", "Kazakhstan": "Astana", "Uzbekistan": "Tashkent",
    "Turkmenistan": "Ashgabat", "Kyrgyzstan": "Bishkek", "Tajikistan": "Dushanbe",
    "Saudi Arabia": "Riyadh", "United Arab Emirates": "Abu Dhabi", "Qatar": "Doha",
    "Kuwait": "Kuwait City", "Oman": "Muscat", "Yemen": "Sanaa", "Syria": "Damascus",
    "Lebanon": "Beirut", "Israel": "Jerusalem", "Senegal": "Dakar", "Ghana": "Accra",
    "Tunisia": "Tunis", "Libya": "Tripoli", "Sudan": "Khartoum", "Somalia": "Mogadishu",
    "Uganda": "Kampala", "Tanzania": "Dodoma", "Zambia": "Lusaka", "Zimbabwe": "Harare",
    "Mozambique": "Maputo", "Angola": "Luanda", "Cameroon": "Yaounde", "Kazakhstan": "Astana",
}

FACT = re.compile(r"The capital of ([^()]+?) is ([^().]+)\.")


def capital_truth(country, city):
    name = country.strip()
    if name.lower().startswith("the "):
        name = name[4:].strip()
    name = name.strip().rstrip(".")
    city = city.strip().rstrip(".")
    true_capital = CAPITALS.get(name)
    return true_capital is not None and true_capital.lower() == city.lower()


def transform(expression):
    def fact(match):
        return "True" if capital_truth(match.group(1), match.group(2)) else "False"
    text = FACT.sub(fact, expression)
    text = text.replace(" is greater than or equal to ", " >= ")
    text = text.replace(" is less than or equal to ", " <= ")
    text = text.replace(" is greater than ", " > ")
    text = text.replace(" is less than ", " < ")
    return text


def options(task_input):
    found = {}
    for match in re.finditer(r"^\(([A-E])\)\s*(.*)$", task_input, re.M):
        found[match.group(1)] = match.group(2)
    return found


def evaluate(expression):
    return bool(eval(transform(expression), {"__builtins__": {}}, {"max": max, "min": min}))


def trace(expression, limit=40):
    text = transform(expression)
    tree = ast.parse(text, mode="eval")
    rows = []
    for node in ast.walk(tree):
        if len(rows) >= limit:
            break
        if isinstance(node, (ast.BoolOp, ast.UnaryOp, ast.Compare, ast.Call)):
            try:
                value = bool(eval(compile(ast.Expression(node), "<trace>", "eval"),
                                   {"__builtins__": {}}, {"max": max, "min": min}))
            except Exception:
                continue
            rows.append((ast.unparse(node), value))
    rows.sort(key=lambda row: -len(row[0]))
    return text, rows


def explain(task_input):
    opts = options(task_input)
    lines = []
    for letter, expression in sorted(opts.items()):
        text, rows = trace(expression)
        value = evaluate(expression)
        lines.append(f"({letter}) = {value}")
        for node, node_value in rows[:6]:
            lines.append(f"    {node}  ->  {value_of(node_value)}")
    truths = [letter for letter, expression in opts.items() if evaluate(expression)]
    return lines, truths


def value_of(flag):
    return "True" if flag else "False"


def main():
    task = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
        r"C:/Users/epicc/AppData/Local/hermes/cache/scratch/bench/bbeh/bbeh/benchmark_tasks/"
        r"bbeh_boolean_expressions/task.json")
    items = json.loads(task.read_text(encoding="utf-8"))["examples"]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    hits = 0
    for index, item in enumerate(items[:limit]):
        try:
            lines, truths = explain(item["input"])
        except Exception as exc:
            print(index, "ERROR", exc)
            continue
        target = item["target"].strip("()")
        ok = truths == [target]
        hits += ok
        print(index, "truths", truths, "target", target, "OK" if ok else "MISMATCH")
    print("accuracy", hits, "/", min(limit, len(items)))


if __name__ == "__main__":
    main()
