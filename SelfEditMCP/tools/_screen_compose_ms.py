import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P = json.load(open(ROOT / "trials/evolution/compose-frob2.proposal.json", encoding="utf-8-sig"))
L, R = P["lefts"], P["Rights"] if "Rights" in P else P["rights"]
tot = math.sqrt(sum(v * v for row in L for v in row)) or 1.0
rng = random.Random(79)
randL = [[rng.gauss(0, 1) / tot for _ in row] for row in L]

TOKENS = ROOT / "trials/tokens/multistep-task.tokens"
TARGETS = "35,no"

def run(lefts, tag):
    tmp = ROOT / "trials" / "projection" / f"ms-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": len(lefts), "tensor": P["tensor"], "lefts": lefts, "rights": R}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "kl": c["kl"]}

res = {"rank": 2, "frobenius": 0.159, "case": "multistep_arithmetic-0", "gold": "35", "real": [], "random": []}
for _ in range(3):
    res["real"].append(run(L, "real"))
    res["random"].append(run(randL, "rand"))
print(json.dumps(res, indent=1)[:1400])
(ROOT / "trials/evolution/compose-multistep-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")