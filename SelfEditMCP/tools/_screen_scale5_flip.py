import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "adapters/f31183d007d06db7f82f21cc.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
alpha = d.get("alpha", 1.0)
scaled = [-5.0 * alpha * v for v in u]
norm = math.sqrt(sum(v * v for v in scaled)) or 1.0
rng = random.Random(89)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(left, tag):
    tmp = ROOT / "trials" / "projection" / f"scale5flip-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [left], "rights": [u]}), encoding="utf-8")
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

res = {"adapter": "f31183d0", "scale": 5, "alpha": alpha, "real": [], "random": []}
for _ in range(2):
    res["real"].append(run(scaled, "real"))
    res["random"].append(run(rand, "rand"))
print(json.dumps(res, indent=1)[:1200])
(ROOT / "trials/evolution/scale5-flip-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
