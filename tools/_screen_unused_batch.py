import json, math, random, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TARGETS = "1,0,1"
TOKENS = ROOT / "trials/tokens/sarc-decode.tokens"

AIDS = ["4def4bf33d6dafeab69907c9", "032c1194f04bd8133ef6f31c", "a6d3b7e155491953edac869a"]

def dense(d):
    u = [0.0] * d["output_dim"]
    for i, v in d["unit_direction"]:
        u[int(i)] = float(v)
    return u

def run(layer, tensor, lefts, rights, tag):
    tmp = ROOT / "trials" / "projection" / f"unused-batch-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    prop = {"rank": len(lefts), "tensor": tensor, "lefts": lefts, "rights": rights}
    p = tmp / "proposal.json"
    p.write_text(json.dumps(prop), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS,
           "--layer", str(layer), "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return None
    c = d["candidates"][0]; tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"]}

results = {}
for aid in AIDS:
    d = json.load(open(ROOT / "adapters" / f"{aid}.json", encoding="utf-8-sig"))
    if d.get("format") != "strata.output-projection.rank1.v1":
        results[aid] = "SKIP_FORMAT"; continue
    layer = int(re.search(r"blk\.(\d+)\.", d["tensor"]).group(1))
    u = dense(d)
    norm = math.sqrt(sum(v * v for v in u)) or 1.0
    rng = random.Random(11)
    rand = [rng.gauss(0, 1) / norm for _ in u]
    real, rnd = [], []
    for _ in range(3):
        real.append(run(layer, d["tensor"], [u], [u], aid))
        rnd.append(run(layer, d["tensor"], [rand], [rand], aid + "-r"))
    results[aid] = {"layer": layer, "alpha": d.get("alpha"), "real": real, "random": rnd}
    print(aid, "L", layer, json.dumps(results[aid])[:300])

(ROOT / "trials/evolution/unused-batch-screen.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
print("wrote trials/evolution/unused-batch-screen.json")