"""Control arms for a packed CAA adapter: real direction vs sign-flip vs random same-norm.
Measures differential stability on pair17-fail (targets yes,no), 3 repeats per arm.
No server restart; uses resident diagnostic endpoint via fast-loop helpers.
"""
import json, math, random, struct, subprocess, sys, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = json.load(open(ROOT / "adapters/87735e7d128ff9d495cb720f.json", encoding="utf-8-sig"))
TOKENS = (ROOT / "trials/tokens/pair17-fail.tokens").read_text().replace(",", " ").split()
TARGETS = ["yes", "no"]
REPEATS = 3


def descriptor(lefts, rights):
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex
    tmp.mkdir(parents=True)
    prop = {"rank": len(lefts), "tensor": ADAPTER["tensor"], "lefts": lefts, "rights": rights}
    p = tmp / "proposal.json"
    p.write_text(json.dumps(prop), encoding="utf-8")
    return str(p)


def run(desc):
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(ROOT / "trials/tokens/pair17-fail.tokens"),
           "--targets", ",".join(TARGETS), "--layer", str(LAYER),
           "--proposal", desc]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return None
    c = d["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS} | {"mb": c["margin_base"], "mc": c["margin_cand"]}


import re
LAYER = int(re.search(r"blk\.(\d+)\.", ADAPTER["tensor"]).group(1))
pairs = ADAPTER["unit_direction"]
u = [0.0] * ADAPTER["output_dim"]
for idx, val in pairs:
    u[int(idx)] = float(val)
norm = math.sqrt(sum(v * v for v in u))
rng = random.Random(1234)
rand = [rng.gauss(0, 1) / norm for _ in u]  # same expected norm as u

arms = {
    "real": descriptor([u], [u]),
    "flip": descriptor([[-v for v in u]], [[-v for v in u]]),
    "random": descriptor([rand], [rand]),
}

results = {}
for name, desc in arms.items():
    runs = [run(desc) for _ in range(REPEATS)]
    results[name] = runs
    print(name, json.dumps(runs))

# summarize differential stability: sign consistency and mean |delta|
for name, runs in results.items():
    if any(r is None for r in runs):
        print(name, "SCREEN_FAIL"); continue
    diffs = {k: [r[k] for r in runs] for k in TARGETS}
    stable = all(all(v > 0 for v in vals) or all(v < 0 for v in vals) for vals in diffs.values())
    print(name, "stable_sign:", stable, "means:", {k: round(sum(v)/len(v), 3) for k, v in diffs.items()})

(ROOT / "trials/evolution/caa-controls.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
print("wrote trials/evolution/caa-controls.json")