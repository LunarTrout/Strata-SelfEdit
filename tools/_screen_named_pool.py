import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "trials" / "evolution"

CASES = {
    "pair17-fail": ("trials/tokens/pair17-fail.tokens", "yes,no"),
    "screen-word_sorting-0": ("trials/tokens/screen-word_sorting-0.tokens", "2,3"),
}
NAMED = [p for p in sorted(EV.glob("*.proposal.json")) if not re.match(r"^[0-9a-f]{40}\.", p.name)]
SKIP = {"l19-gentle", "l19-mid", "l19-compile-rank4", "ridge-l23-attn_output", "ridge-l13-ssm_out"}

def layer_of(name):
    m = re.search(r"l(\d+)", name)
    return int(m.group(1)) if m else 23

def screen(prop, layer, case):
    tfile, targets = CASES[case]
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(ROOT / tfile), "--targets", targets, "--layer", str(layer),
           "--proposal", str(EV / f"{prop}.proposal.json")]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return None
    c = d["candidates"][0]; tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in targets.split(",")} | {"mb": c["margin_base"], "mc": c["margin_cand"]}

rows = []
for p in NAMED:
    name = p.stem.replace(".proposal", "")
    if name in SKIP:
        continue
    layer = layer_of(name)
    for case in CASES:
        runs = [screen(name, layer, case) for _ in range(3)]
        if any(r is None for r in runs):
            rows.append((name, layer, case, "FAIL")); continue
        keys = [k for k in runs[0] if k not in ("mb", "mc")]
        stab = all(all(r[k] > 0 for r in runs) or all(r[k] < 0 for r in runs) for k in keys)
        big = any(abs(r[k]) > 0.7 for r in runs for k in keys)
        rows.append((name, layer, case, f"stab={stab} big={big}", {k: [r[k] for r in runs] for k in keys}))

passes = [r for r in rows if isinstance(r[3], str) and "stab=True big=True" in r[3]]
for r in rows:
    print(r[0], "L"+str(r[1]), r[2], r[3] if not isinstance(r[3], dict) else "", json.dumps(r[4])[:160] if len(r) > 4 else "")
print("PASSES:", len(passes), [p[0] for p in passes])
(ROOT / "trials/evolution/named-pool-screen.json").write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")