import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "adapters/f31183d007d06db7f82f21cc.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
alpha = d.get("alpha", 1.0)
left = [-5.0 * alpha * v for v in u]
norm = math.sqrt(sum(v * v for v in left)) or 1.0
rng = random.Random(101)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/multistep-task.tokens"
TARGETS = "35,no"

def run(l, tag):
    tmp = ROOT / "trials" / "projection" / f"chunk4k-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [l], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return None
    c = j["candidates"][0]
    if c.get("margin_cand") is None:
        return None
    return {"mb": c["margin_base"], "mc": c["margin_cand"], "diff": c["margin_cand"] - c["margin_base"], "kl": c["kl"]}

N = 8
res = {"scale": 5, "flip": True, "case": "multistep", "n": N, "real": [], "random": []}
for _ in range(N):
    res["real"].append(run(left, "real"))
    res["random"].append(run(rand, "rand"))
def summarize(runs):
    diffs = [r["diff"] for r in runs if r]
    mb = [r["mb"] for r in runs if r]
    return {"n": len(diffs), "mean_diff": round(sum(diffs)/len(diffs), 4) if diffs else None,
            "sd_diff": round((sum((x-sum(diffs)/len(diffs))**2 for x in diffs)/max(1,len(diffs)-1))**0.5, 4) if diffs else None,
            "mb_range": (round(min(mb),3), round(max(mb),3)) if mb else None}
print("real:", summarize(res["real"]))
print("random:", summarize(res["random"]))
(ROOT / "trials/evolution/diff-margin-chunk4k.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
