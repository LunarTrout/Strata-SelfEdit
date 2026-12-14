"""Fork-arm repeatability on the aligned common prefix of pair17 (fail vs success).

Arms: bare (no proposal), sham (tiny random), neutral donor, real donor
(effect-direction proposal), rollback (negated real). 2 repeats each.
Uses fast-loop on a truncated shared prefix so each prefill stays ~1 s.
"""
import json, math, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
fail = [int(x) for x in (ROOT / "trials/tokens/pair17-fail.tokens").read_text().replace(",", " ").split()]
succ = [int(x) for x in (ROOT / "trials/tokens/pair17-success.tokens").read_text().replace(",", " ").split()]

n = min(len(fail), len(succ))
k = 0
while k < n and fail[k] == succ[k]:
    k += 1
print("common prefix tokens:", k, "of", len(fail), "/", len(succ))
PREF = max(64, min(k, 600))
tokens = fail[:PREF]
tp = ROOT / "trials/tokens/pair17-prefix.tokens"
tp.write_text(",".join(map(str, tokens)), encoding="utf-8")
print("prefix used:", PREF, "tokens ->", tp.relative_to(ROOT))

EFF = json.load(open(ROOT / "trials/evolution/effect-direction-l23-v2.proposal.json", encoding="utf-8-sig"))
L, R = EFF["lefts"][0], EFF["rights"][0]
rng = random.Random(3)
sham = [rng.gauss(0, 1) for _ in L]
norm = math.sqrt(sum(v * v for v in sham))
sham = [v / norm for _ in [0] for v in sham]

def run(prop, tag):
    tmp = ROOT / "trials" / "projection" / f"fork-arms-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    if prop:
        p.write_text(json.dumps(prop), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(tp), "--targets", "yes,no", "--layer", "23"]
    if prop:
        cmd += ["--proposal", str(p)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {kk: tg.get("delta", {}).get(kk) for kk in ("yes", "no")} | {"mb": c["margin_base"], "kl": c["kl"]}

arms = {
    # fast-loop needs a proposal to produce a candidate arm; zero-left = identity edit
    "bare": {"rank": 1, "tensor": EFF["tensor"], "lefts": [[0.0] * len(L)], "rights": [R]},
    "sham": {"rank": 1, "tensor": EFF["tensor"], "lefts": [sham], "rights": [R]},
    "real": {"rank": 1, "tensor": EFF["tensor"], "lefts": [L], "rights": [R]},
    "rollback": {"rank": 1, "tensor": EFF["tensor"], "lefts": [[-v for v in L]], "rights": [R]},
}
res = {"prefix_tokens": PREF, "common_prefix": k, "arms": {}}
for name, prop in arms.items():
    res["arms"][name] = [run(prop, name) for _ in range(2)]
print(json.dumps(res, indent=1)[:1800])
(ROOT / "trials/evolution/fork-arm-repeatability.json").write_text(json.dumps(res, indent=1), encoding="utf-8")