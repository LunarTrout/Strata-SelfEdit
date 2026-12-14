import json, math, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

used = set()
for f in ROOT.glob("trials/*.json"):
    try:
        d = json.load(open(f, encoding="utf-8-sig"))
    except Exception:
        continue
    if isinstance(d, dict):
        if d.get("adapter_id"):
            used.add(d["adapter_id"])
        b = d.get("bundle")
        if isinstance(b, dict) and b.get("adapter_id"):
            used.add(b["adapter_id"])

scored = []
for f in sorted(ROOT.glob("adapters/*.json")):
    aid = f.stem
    if aid in used:
        continue
    d = json.load(open(f, encoding="utf-8-sig"))
    if d.get("format") != "strata.output-projection.rank1.v1":
        continue
    pairs = d["unit_direction"]
    dense = [0.0] * d["output_dim"]
    for i, v in pairs:
        dense[int(i)] = float(v)
    scored.append((abs(d.get("alpha", 1.0)) * math.sqrt(sum(v*v for v in dense)), aid, d, dense))

scored.sort(reverse=True)
print("top unused by |alpha|*norm:", [(round(s[0],3), s[1]) for s in scored[:5]])

# pointwise screen top-1 vs random control on short tokens
LAYER = int(re.search(r"blk\.(\d+)\.", scored[0][2]["tensor"]).group(1))
TOKENS_FILE = ROOT / "trials/tokens/sarc-decode.tokens"
TARGETS = "1,0,1"

def run(layer, lefts, rights):
    tmp = ROOT / "trials" / "projection" / "unused-screen"
    tmp.mkdir(parents=True, exist_ok=True)
    prop = {"rank": len(lefts), "tensor": scored[0][2]["tensor"], "lefts": lefts, "rights": rights}
    p = tmp / f"proposal-{layer}-{len(lefts)}.json"
    p.write_text(json.dumps(prop), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS_FILE), "--targets", TARGETS,
           "--layer", str(layer), "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return None
    c = d["candidates"][0]; tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "mc": c["margin_cand"]}

u = scored[0][3]
import random
rng = random.Random(7)
norm = math.sqrt(sum(v*v for v in u)) or 1.0
rand = [rng.gauss(0,1)/norm for _ in u]
res = {"adapter": scored[0][1], "layer": LAYER, "real": [], "random": []}
for _ in range(3):
    res["real"].append(run(LAYER, [u], [u]))
    res["random"].append(run(LAYER, [rand], [rand]))
print(json.dumps(res, indent=1)[:1200])
(ROOT / "trials/evolution/unused-top-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")