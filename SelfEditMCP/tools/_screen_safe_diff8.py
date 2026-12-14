import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "adapters/5a6aff41e98e67b37b6b1a3c.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
alpha = d.get("alpha", 1.0)
left = [5.0 * alpha * v for v in u]
norm = math.sqrt(sum(v * v for v in left)) or 1.0
rng = random.Random(103)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(l, tag):
    tmp = ROOT / "trials" / "projection" / f"safe8-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [l], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p),
           "--chunk", "4096"]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return None
    c = j["candidates"][0]
    if c.get("margin_cand") is None:
        return None
    return {"mb": c["margin_base"], "mc": c["margin_cand"], "diff": c["margin_cand"] - c["margin_base"], "kl": c["kl"]}

def summarize(runs):
    diffs = [r["diff"] for r in runs if r]
    mb = [r["mb"] for r in runs if r]
    n = len(diffs)
    mean = sum(diffs)/n if n else float("nan")
    sd = (sum((x-mean)**2 for x in diffs)/max(1, n-1))**0.5
    return {"n": n, "mean_diff": round(mean, 4), "sd_diff": round(sd, 4), "mb_range": (round(min(mb),3), round(max(mb),3))}

res = {"adapter": "5a6aff41", "scale": 5, "case": "dyck", "chunk": 4096, "n": 8, "real": [], "random": []}
for _ in range(8):
    res["real"].append(run(left, "real"))
    res["random"].append(run(rand, "rand"))
print("real:", summarize(res["real"]))
print("random:", summarize(res["random"]))
(ROOT / "trials/evolution/safe-diff-chunk4k.json").write_text(json.dumps(res, indent=1), encoding="utf-8")