import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
AID = "f31183d007d06db7f82f21cc"
d = json.load(open(ROOT / "adapters" / f"{AID}.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
norm = math.sqrt(sum(v * v for v in u)) or 1.0
rng = random.Random(23)
rand = [rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/rare-mineral-task.tokens"

def run(lefts, tag):
    tmp = ROOT / "trials" / "projection" / f"rarel-final-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [lefts], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--layer", "23", "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    return {"kl": c.get("kl"), "cos": c.get("cos"), "mb": c.get("margin_base"), "mc": c.get("margin_cand")}

res = {"adapter": AID, "tokens": 354, "real": [], "random": []}
for _ in range(3):
    res["real"].append(run(u, "real"))
    res["random"].append(run(rand, "rand"))
print(json.dumps(res, indent=1)[:1400])
(ROOT / "trials/evolution/rare-finalization-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
