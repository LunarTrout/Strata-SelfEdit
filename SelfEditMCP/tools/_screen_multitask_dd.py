import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "adapters/574862702f61f12128a20bde.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
alpha = d.get("alpha", 1.0)
left = [5.0 * alpha * v for v in u]
norm = math.sqrt(sum(v * v for v in left)) or 1.0
rng = random.Random(107)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in u]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = ["11", "no"]

def run(l, tag):
    tmp = ROOT / "trials" / "projection" / f"mtdd-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [l], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", ",".join(TARGETS), "--layer", "23",
           "--proposal", str(p), "--chunk", "4096"]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return None
    c = j["candidates"][0]
    tg = c.get("target") or {}
    if not tg:
        return None
    return {k: tg.get("delta", {}).get(k) for k in TARGETS}

def summarize(runs):
    vals = [r["11"] - r["no"] for r in runs if r and r.get("11") is not None and r.get("no") is not None]
    n = len(vals)
    mean = sum(vals)/n if n else float("nan")
    sd = (sum((x-mean)**2 for x in vals)/max(1, n-1))**0.5
    return {"n": n, "mean_dd": round(mean, 4), "sd_dd": round(sd, 4), "vals": [round(v,2) for v in vals]}

res = {"adapter": "57486270", "scale": 5, "flip": False, "case": "dyck", "chunk": 4096, "n": 8, "real": [], "random": []}
for _ in range(8):
    res["real"].append(run(left, "real"))
    res["random"].append(run(rand, "rand"))
print("real dd:", summarize(res["real"]))
print("random dd:", summarize(res["random"]))
(ROOT / "trials/evolution/multitask-delta-diff.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
