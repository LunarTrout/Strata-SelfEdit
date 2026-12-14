import json, math, random, re, subprocess, sys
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
    if aid in used or f.stem.startswith(("f3e58e6b", "4def4bf3", "032c1194", "a6d3b7e1", "5a6aff41", "fea9b15d", "f45995e3", "f31183d0")):
        continue
    d = json.load(open(f, encoding="utf-8-sig"))
    if d.get("format") != "strata.output-projection.rank1.v1":
        continue
    u = [0.0] * d["output_dim"]
    for i, v in d["unit_direction"]:
        u[int(i)] = float(v)
    scored.append((abs(d.get("alpha", 1.0)) * math.sqrt(sum(v * v for v in u)), aid, d, u))
scored.sort(reverse=True)
top = scored[:3]
print("top unused:", [(round(s[0], 2), s[1]) for s in top])

TOKENS = ROOT / "trials/tokens/screen-web_of_lies-0.tokens"
TARGETS = "yes,no"

def run(tensor, lefts, rights, tag):
    tmp = ROOT / "trials" / "projection" / f"woolpool-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": len(lefts), "tensor": tensor, "lefts": lefts, "rights": rights}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:120]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "kl": c["kl"]}

res = {}
rng = random.Random(41)
for score, aid, d, u in top:
    layer = int(re.search(r"blk\.(\d+)\.", d["tensor"]).group(1))
    norm = math.sqrt(sum(v * v for v in u)) or 1.0
    rand = [rng.gauss(0, 1) / norm for _ in u]
    real_runs, rand_runs = [], []
    for _ in range(4):
        cmd_layer = layer
        real_runs.append(run(d["tensor"], [u], [u], aid + "-r"))
        rand_runs.append(run(d["tensor"], [rand], [rand], aid + "-s"))
    res[aid] = {"layer": layer, "alpha": d.get("alpha"), "score": round(score, 2), "real": real_runs, "random": rand_runs}
    print(aid, "L", layer, json.dumps(res[aid])[:260])
(ROOT / "trials/evolution/wol-pool-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
