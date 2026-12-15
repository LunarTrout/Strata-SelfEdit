"""Independent oracle for BBEH hyperbaton-0: derive true adjective-order from examples, check options.

CPU only. Parses the example sentences, builds category precedence constraints, topologically sorts
them into a total order, then validates each option A-J against that order. Reports which options are
correct (oracle target = D) and the specific relation each wrong option violates.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CAT = {
    "opinion": {"nice", "good", "lovely", "terrible", "awful", "silly", "ridiculous", "obnoxious", "mysterious", "repulsive", "wonderful"},
    "purpose": {"walking", "drinking", "exercise", "whittling", "typing", "snorkeling", "hiking", "eating", "smoking", "driving"},
    "origin": {"chinese", "brazilian", "ethiopian", "mexican", "russian", "turkish", "vietnamese", "thai", "pakistani", "bangladeshi", "nigerian", "congolese", "filipino", "japanese", "iranian", "german", "indian", "indonesian", "egyptian"},
    "material": {"cloth", "leather", "fiberglass", "cardboard", "steel", "iron", "plastic", "wool", "canvas", "glass", "rubber", "wood"},
    "age": {"old", "ancient", "brand-new", "old-fashioned", "new", "archaic"},
    "color": {"brown", "blue", "red", "teal", "magenta", "violet", "indigo", "aqua", "crimson", "maroon", "gray", "black", "white", "yellow", "pink", "green"},
    "size": {"huge", "small", "big", "tiny", "little", "massive", "enormous", "large", "medium-size", "normal-size", "midsize"},
    "shape": {"spherical", "square", "rectangular", "triangular", "circular", "prismlike", "pyramidal"},
}
WORD2CAT = {w: c for c, ws in CAT.items() for w in ws}


def cats_of(text):
    return [WORD2CAT[w] for w in re.findall(r"[a-z-]+", text.lower()) if w in WORD2CAT]


def derive_order(examples):
    edges = defaultdict(set)  # cat -> set of cats it outranks
    nodes = set(CAT.keys())
    for seq in examples:
        for i in range(len(seq)):
            for j in range(i + 1, len(seq)):
                if seq[i] != seq[j]:
                    edges[seq[i]].add(seq[j])
    # topological sort (Kahn), deterministic by CAT order for ties
    indeg = {n: 0 for n in nodes}
    for a, bs in edges.items():
        for b in bs:
            indeg[b] += 1
    order = []
    ready = [n for n in CAT.keys() if indeg[n] == 0]
    while ready:
        ready.sort(key=lambda n: list(CAT.keys()).index(n))
        n = ready.pop(0)
        order.append(n)
        for m in edges.get(n, ()):
            indeg[m] -= 1
            if indeg[m] == 0:
                ready.append(m)
    return order, edges


def validate(seq, rank):
    """Return list of violated pairs (a before b but rank[a] > rank[b])."""
    viol = []
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if rank[seq[i]] > rank[seq[j]]:
                viol.append((seq[i], seq[j]))
    return viol


def main():
    d = json.loads((ROOT / "bench" / "bbeh23.json").read_text(encoding="utf-8"))
    rows = d if isinstance(d, list) else d["cases"]
    c = next(x for x in rows if x["id"] == "hyperbaton-0")
    inp = c["input"]
    prompt = inp["prompt"] if isinstance(inp, dict) else inp
    target = c.get("target") or (inp.get("answer") if isinstance(inp, dict) else None)

    examples = []
    for m in re.finditer(r"\((\d+)\)\s+([a-z][^()]*)", prompt):
        body = m.group(2).strip()
        seq = cats_of(body)
        if seq:
            examples.append(seq)
    order, edges = derive_order(examples)
    rank = {cat: i for i, cat in enumerate(order)}
    print("derived total order (high->low):", " > ".join(order))
    print("examples parsed:", len(examples), "target:", target)

    opts = {}
    for m in re.finditer(r"\(([A-J])\)\s+([a-z][^\n]*)", prompt):
        opts[m.group(1)] = cats_of(m.group(2))
    correct = []
    for letter in sorted(opts):
        seq = opts[letter]
        viol = validate(seq, rank)
        ok = not viol
        if ok:
            correct.append(letter)
        print(f"  {letter}: {'OK' if ok else 'VIOL '+str(viol[:3])}  cats={seq}")
    print("oracle-correct options:", "".join(correct), "| target:", target, "| match:", "".join(correct) == target)


if __name__ == "__main__":
    main()