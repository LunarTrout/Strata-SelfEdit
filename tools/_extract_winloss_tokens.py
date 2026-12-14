"""Extract prompt+answer token sequences for a contrastable case's win leg and loss leg."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def find_legs(case):
    wins, losses = [], []
    for p in ROOT.glob("trials/*/result.json"):
        try:
            r = json.load(open(p))
        except Exception:
            continue
        for pr in r.get("pairs", []):
            if pr.get("case") != case:
                continue
            v = str(pr.get("verdict", "")).lower()
            rec = {"trial": p.parent.name, "verdict": v,
                   "base_content": (pr.get("base") or {}).get("content", ""),
                   "cand_content": (pr.get("candidate") or {}).get("content", "")}
            if v == "win":
                wins.append(rec)
            elif v in ("loss", "both_failed"):
                losses.append(rec)
    return wins, losses


for case in ["transition-a", "word_sorting-1", "probe-0"]:
    w, l = find_legs(case)
    print(case, "wins=", len(w), "losses=", len(l))
    if w:
        print("  win trial", w[0]["trial"], "base_len", len(w[0]["base_content"]), "cand_len", len(w[0]["cand_content"]))
    if l:
        print("  loss trial", l[0]["trial"], "base_len", len(l[0]["base_content"]), "cand_len", len(l[0]["cand_content"]))