"""Independent evaluator v2 for hyperbaton-0: hyphenated adjectives as single tokens, topological ranks."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "bench" / "bbeh23.json").read_text(encoding="utf-8"))
case = next(c for c in data["cases"] if c["id"] == "hyperbaton-0")
text = case["input"]

edges = set()
for m in re.finditer(r"\((\d+)\)\s+(.+)", text):
    words = m.group(2).split()
    for i in range(len(words) - 1):
        edges.add((words[i], words[i + 1]))

nodes = sorted({n for e in edges for n in e})
# Kahn topological ranks
indeg = {n: 0 for n in nodes}
adj = {n: [] for n in nodes}
for a, b in edges:
    adj[a].append(b)
    indeg[b] += 1
queue = [n for n in nodes if indeg[n] == 0]
rank = {}
order = []
while queue:
    n = queue.pop(0)
    order.append(n)
    rank[n] = len(order)
    for m in adj[n]:
        indeg[m] -= 1
        if indeg[m] == 0:
            queue.append(m)
cycle = len(order) != len(nodes)

def consistent(seq):
    idx = [rank[w] for w in seq if w in rank]
    return all(idx[i] < idx[j] for i in range(len(idx)) for j in range(i + 1, len(idx)))

for m in re.finditer(r"\(([A-J])\)\s+(.+)", text):
    letter, words = m.group(1), m.group(2).split()
    print(letter, "consistent=", consistent(words), "|", " ".join(words[:6]))
print("oracle:", case["target"], "cycle:", cycle)