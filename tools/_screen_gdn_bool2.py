import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P = json.load(open(ROOT / "trials/evolution/gdn-l22-contrast.proposal.json", encoding="utf-8-sig"))
L, R = P["lefts"][0], P["rights"][0]
norm = math.sqrt(sum(v * v for v in L)) or 1.0
rng = random.Random(113)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in L]
left = [5.0 * v for v in L]

TOKENS = ROOT / "trials/tokens/boolean_expressions-0-task.tokens"
TARGETS = "(A),no"

def run(l, tag):
    tmp = ROOT / "trials" / "projection" / f"gdnscreen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": P["tensor"], "lefts": [l], "rights": [R]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "22",
           "--proposal", str(p), "--chunk", "4096"]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    if not tg:
        return None
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")}

def summarize(runs):
    vals = [r["(A)"] - r["no"] for r in runs if r and "(A)" in r and "no" in r]
    n = len(vals)
    mean = sum(vals) / n if n else float("nan")
    sd = (sum((x - mean) ** 2 for x in vals) / max(1, n - 1)) ** 0.5
    return {"n": n, "mean_dd": round(mean, 4), "sd_dd": round(sd, 4)}

res = {"adapter": "5a62aad1", "tensor": P["tensor"], "scale": 5, "case": "boolean", "real": [], "random": []}
for _ in range(8):
    res["real"].append(run(left, "real"))
    res["random"].append(run(rand, "rand"))
print("real:", summarize(res["real"]))
print("random:", summarize(res["random"]))
(ROOT / "trials/evolution/gdn-boolean-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")