import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P = json.load(open(ROOT / "trials/evolution/fit-l23-decode.proposal.json", encoding="utf-8-sig"))
L, R = P["lefts"][0], P["rights"][0]
norm = math.sqrt(sum(v * v for v in L)) or 1.0
rng = random.Random(53)
rand = [rng.gauss(0, 1) / norm for _ in L]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(lefts, tag):
    tmp = ROOT / "trials" / "projection" / f"fit-screen-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": P["tensor"], "lefts": [lefts], "rights": [R]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "kl": c["kl"]}

res = {"adapter_proposal": "fit-l23-decode", "real": [], "random": []}
for _ in range(3):
    res["real"].append(run(L, "real"))
    res["random"].append(run(rand, "rand"))
print(json.dumps(res, indent=1)[:1400])
(ROOT / "trials/evolution/fit-l23-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")