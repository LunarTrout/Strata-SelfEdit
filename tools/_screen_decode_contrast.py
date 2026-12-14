import json, math, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/projection/76001b5c8b6c4eceacb8ba789460bcb6.proposal.json", encoding="utf-8-sig"))
L, R = src["left"], src["right"]
prop = {"rank": 1, "tensor": "blk.23.attn_output.weight", "lefts": [L], "rights": [R]}
normL = math.sqrt(sum(v * v for v in L)) or 1.0
rng = random.Random(17)
randL = [rng.gauss(0, 1) / normL for _ in L]

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(lefts, tag):
    tmp = ROOT / "trials" / "projection" / f"decode-contrast-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": prop["tensor"], "lefts": [lefts], "rights": [R]}), encoding="utf-8")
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

res = {"source_shift": src["applied_relative_shift"], "gain": src["gain"], "real": [], "random": []}
for _ in range(2):
    res["real"].append(run(L, "real"))
    res["random"].append(run(randL, "rand"))
print(json.dumps(res, indent=1)[:1200])
(ROOT / "trials/evolution/decode-contrast-screen.json").write_text(json.dumps(res, indent=1), encoding="utf-8")