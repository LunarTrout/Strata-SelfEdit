import json, math, random, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

AID = "5a6aff41e98e67b37b6b1a3c"
d = json.load(open(ROOT / "adapters" / f"{AID}.json", encoding="utf-8-sig"))
LAYER = int(re.search(r"blk\.(\d+)\.", d["tensor"]).group(1))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
norm = math.sqrt(sum(v * v for v in u))
rng = random.Random(99)
rand = [rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(lefts, rights, tag):
    tmp = ROOT / "trials" / "projection" / f"mpair-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    prop = {"rank": len(lefts), "tensor": d["tensor"], "lefts": lefts, "rights": rights}
    p = tmp / "proposal.json"
    p.write_text(json.dumps(prop), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS,
           "--layer", str(LAYER), "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:160]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "kl": c["kl"]}

res = {"adapter": AID, "layer": LAYER, "diff_norm": 0.849263, "real": [], "random": []}
for _ in range(3):
    res["real"].append(run([u], [u], "real"))
    res["random"].append(run([rand], [rand], "rand"))
print(json.dumps(res, indent=1)[:1500])
(ROOT / "trials/evolution/dyck-multipair-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
