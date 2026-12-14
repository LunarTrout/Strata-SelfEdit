import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROP = ROOT / "trials/evolution/effect-direction-l23-v2.proposal.json"
d = json.load(open(PROP, encoding="utf-8-sig"))
L = d["lefts"][0]; R = d["rights"][0]
normL = math.sqrt(sum(v * v for v in L))
rng = random.Random(5)
randL = [rng.gauss(0, 1) / normL for _ in L]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(lefts, rights, tag):
    tmp = ROOT / "trials" / "projection" / f"eff-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    prop = {"rank": 1, "tensor": d["tensor"], "lefts": [lefts], "rights": [rights]}
    p = tmp / "proposal.json"; p.write_text(json.dumps(prop), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23",
           "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:160]}
    c = j["candidates"][0]; tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "kl": c["kl"]}

res = {"adapter_proposal": str(PROP.relative_to(ROOT)), "real": [], "random": []}
for _ in range(3):
    res["real"].append(run(L, R, "real"))
    res["random"].append(run(randL, R, "rand"))
print(json.dumps(res, indent=1)[:1400])
(ROOT / "trials/evolution/effect-direction-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")