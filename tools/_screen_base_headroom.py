import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "adapters/5a6aff41e98e67b37b6b1a3c.json", encoding="utf-8-sig"))
u = [0.0] * d["output_dim"]
for i, v in d["unit_direction"]:
    u[int(i)] = float(v)
zero = [0.0] * len(u)

TOKENS = ROOT / "trials/tokens/dyck_languages-0-gap.tokens"
TARGETS = "11,no"

def run(l, tag):
    tmp = ROOT / "trials" / "projection" / f"base-headroom-{tag}"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "proposal.json"
    p.write_text(json.dumps({"rank": 1, "tensor": d["tensor"], "lefts": [l], "rights": [u]}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(TOKENS), "--targets", TARGETS, "--layer", "23", "--proposal", str(p),
           "--chunk", "4096"]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        j = json.loads(out.stdout)
    except Exception:
        return {"err": (out.stderr or out.stdout)[:140]}
    c = j["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("base", {}).get(k) for k in TARGETS.split(",")} | {"mb": c["margin_base"], "letters": c.get("letters")}

runs = [run(zero, "z") for _ in range(3)]
print(json.dumps(runs, indent=1)[:900])
(ROOT / "trials/evolution/dyck-base-headroom.json").write_text(json.dumps(runs, indent=1), encoding="utf-8")