import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P = json.load(open(ROOT / "trials/evolution/compose-frob2.proposal.json", encoding="utf-8-sig"))
L, R = P["lefts"], P["rights"]
scaled = [[5.0 * v for v in row] for row in L]
tot = math.sqrt(sum(v * v for row in scaled for v in row)) or 1.0
rng = random.Random(83)
randL = [[5.0 * rng.gauss(0, 1) / tot for _ in row] for row in L]

TOKENS = ROOT / "trials/tokens/multistep-task.tokens"
TARGETS = "35,no"

def run(lefts, tag):
    tmp = ROOT / "trials" / "projection" / f"sens-screen-{tag}"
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
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"kl": c["kl"], "cos": c.get("cos")}

res = {"scale": 5, "real": [], "random": []}
for _ in range(2):
    res["real"].append(run(scaled, "real"))
    res["random"].append(run(randL, "rand"))
print(json.dumps(res, indent=1)[:1200])
(ROOT / "trials/evolution/screen-sensitivity.json").write_text(json.dumps(res, indent=1), encoding="utf-8")