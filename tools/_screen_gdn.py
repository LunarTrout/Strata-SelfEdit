import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

CASES = {
    "pair17-fail": ("trials/tokens/pair17-fail.tokens", "yes,no"),
    "screen-word_sorting-0": ("trials/tokens/screen-word_sorting-0.tokens", "2,3"),
}
PROPS = [("ridge-l13-ssm_out", 13), ("l19-gentle", 19)]

def screen(prop, layer, case):
    tfile, targets = CASES[case]
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(ROOT / tfile), "--targets", targets,
           "--layer", str(layer),
           "--proposal", str(ROOT / "trials/evolution" / f"{prop}.proposal.json")]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return {"err": out.stderr.strip()[:200]}
    c = d["candidates"][0]
    tg = c.get("target") or {}
    res = {k: tg.get("delta", {}).get(k) for k in targets.split(",")}
    res["margin_b"] = c["margin_base"]; res["margin_c"] = c["margin_cand"]
    return res

for prop, layer in PROPS:
    pf = ROOT / "trials/evolution" / f"{prop}.proposal.json"
    if not pf.exists():
        print(prop, "MISSING"); continue
    for case in CASES:
        runs = [screen(prop, layer, case) for _ in range(3)]
        print(prop, "L"+str(layer), case, json.dumps(runs)[:400])