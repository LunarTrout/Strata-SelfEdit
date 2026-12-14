import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
bench = json.load(open(ROOT / "bench/bbeh23.json", encoding="utf-8-sig"))
cs = {c["id"]: c for c in bench["cases"]}

for cid in ("object_counting-0", "boolean_expressions-0"):
    txt = ROOT / f"trials/tokens/{cid}-task.txt"
    txt.write_text(cs[cid]["input"], encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/mk-tokens-from-text.py"),
                        str(txt), "--out", str(ROOT / f"trials/tokens/{cid}-task.tokens")],
                       capture_output=True, text=True, encoding="utf-8")
    print(cid, r.stdout.strip()[:120], r.stderr.strip()[:120])

d = json.load(open(ROOT / "adapters/c50c90fe0413875d88f3e874.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
alpha = d.get("alpha", 1.0)
left = [5.0 * alpha * v for v in u]
norm = math.sqrt(sum(v * v for v in left)) or 1.0
rng = random.Random(109)
rand = [5.0 * rng.gauss(0, 1) / norm for _ in u]

CASES = {"object_counting-0": "2301", "boolean_expressions-0": "(A)"}

def run(tokens, targets, l, tag):
    tmp = ROOT / "trials" / "projection" / f"gap-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [l], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(tokens), "--targets", targets, "--layer", "23",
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
    return {k: tg.get("delta", {}).get(k) for k in targets.split(",")}

def summarize(runs):
    vals = [r[list(r.keys())[0]] - r[list(r.keys())[1]] for r in runs if r and len(r) == 2]
    n = len(vals)
    mean = sum(vals) / n if n else float("nan")
    sd = (sum((x - mean) ** 2 for x in vals) / max(1, n - 1)) ** 0.5
    return {"n": n, "mean_dd": round(mean, 4), "sd_dd": round(sd, 4)}

res = {}
for cid, gold in CASES.items():
    tokens = ROOT / f"trials/tokens/{cid}-task.tokens"
    alt = "no" if cid == "boolean_expressions-0" else "2300"
    targets = f"{gold},{alt}"
    real, rnd = [], []
    for _ in range(8):
        real.append(run(tokens, targets, left, cid + "-r"))
        rnd.append(run(tokens, targets, rand, cid + "-s"))
    res[cid] = {"gold": gold, "alt": alt, "real": summarize(real), "random": summarize(rnd)}
    print(cid, json.dumps(res[cid]))
(ROOT / "trials/evolution/genuine-gap-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")