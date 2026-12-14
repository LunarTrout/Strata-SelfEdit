"""Cut one band case back to fewer operations and keep it a valid case.

The settle-band bundle sits too far past the budget wall: at 36-39 operations
the base model spends its whole reasoning allowance and the letter it prints
afterwards is a coin flip, which is why that trial's losses cannot be blamed on
an edit.  The mechanism only becomes observable near the wall -- where base
starts to run out and a model that settles earlier still finishes.  This tool
takes an existing case verbatim, truncates its operation list to K operations,
recomputes who P0 ends up with, and rebuilds the four options so the same
prompt shape and the same oracle (the correct letter at D) survive the cut.
Everything except the number of operations is held fixed.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAIL = ("\n\nQuestion: who is P0's partner after all the operations?\n"
        "(A) {a}\n(B) {b}\n(C) {c}\n(D) {d}\n\n"
        "Work as briefly as you can. Reply with one final line exactly of the form: ANSWER: (X)")


def partner_map(n):
    return {f"P{i}": f"P{i + 1 if i % 2 == 0 else i - 1}" for i in range(n)}


def simulate(n, ops):
    pairs = partner_map(n)
    for a, b in ops:
        pa, pb = pairs[a], pairs[b]
        pairs[a], pairs[b] = pb, pa
        pairs[pa], pairs[pb] = b, a
    return pairs


def build(case, k, index):
    people = [f"P{i}" for i in range(case["n"])]
    ops = [tuple(op) for op in case["ops"][:k]]
    final = simulate(case["n"], ops)
    correct = final["P0"]
    distract = [p for p in people if p != correct and p != "P0"][:3]
    # the corpus puts the right answer at D and the oracle regex is written for that
    options = {"A": distract[0], "B": distract[1], "C": distract[2], "D": correct}
    body = "\r\n".join(f"{i + 1}. {a} swaps partners with {b}" for i, (a, b) in enumerate(ops))
    prompt = case["input"]["prompt"].split("\n\nOperations, applied in this order:")[0]
    prompt += "\n\nOperations, applied in this order:\n" + body + TAIL.format(**{k.lower(): v for k, v in options.items()})
    return {"id": f"{case['id']}-k{k}", "n": case["n"], "nops": k, "ops": ops,
            "answer": "D", "options": options,
            "input": {"prompt": prompt},
            "oracle": {"pattern": r"^ANSWER:\s*\(D\)\s*$"}, "index": index,
            "max_tokens": 4096}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="band-36a")
    ap.add_argument("--source", default="bench/settle-band-cases.json")
    ap.add_argument("--ks", default="26,28,30,32,34,36")
    ap.add_argument("--out", default="bench/band-scan-cases.json")
    args = ap.parse_args()
    source = json.loads((ROOT / args.source).read_text(encoding="utf-8"))
    rows = source if isinstance(source, list) else source["cases"]
    case = next(c for c in rows if c["id"] == args.case)
    cases = [build(case, int(k), i) for i, k in enumerate(args.ks.split(","))]
    payload = {"cases": cases}
    (ROOT / args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in cases:
        print(c["id"], "ops", c["nops"], "answer", c["options"][c["answer"]], "prompt_chars", len(c["input"]["prompt"]))


if __name__ == "__main__":
    main()
