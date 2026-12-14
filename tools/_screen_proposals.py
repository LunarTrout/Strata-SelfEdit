import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

CASES = {
    "pair17-fail": ("trials/tokens/pair17-fail.tokens", "yes,no"),
    "screen-word_sorting-0": ("trials/tokens/screen-word_sorting-0.tokens", "2,3"),
    "screen-web_of_lies-0": ("trials/tokens/screen-web_of_lies-0.tokens", "yes,no"),
}
PROPS = [
    "l19-gentle", "l19-mid", "l19-compile-rank4", "c50-rank4-reprop", "ridge-l23-attn_output",
]

def screen(prop, case):
    tfile, targets = CASES[case]
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
           "--tokens", str(ROOT / tfile), "--targets", targets,
           "--layer", "19" if prop.startswith("l19") or prop.startswith("c50") else "23",
           "--proposal", str(ROOT / "trials/evolution" / f"{prop}.proposal.json")]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        d = json.loads(out.stdout)
    except Exception:
        return None
    c = d["candidates"][0]
    tg = c.get("target") or {}
    return {k: tg.get("delta", {}).get(k) for k in targets.split(",")} | {"margin_b": c["margin_base"], "margin_c": c["margin_cand"]}

rows = []
for prop in PROPS:
    pf = ROOT / "trials/evolution" / f"{prop}.proposal.json"
    if not pf.exists():
        rows.append((prop, "MISSING", "", "")); continue
    for case in CASES:
        vals = [screen(prop, case) for _ in range(3)]
        if any(v is None for v in vals):
            rows.append((prop, case, "SCREEN_FAIL", "")); continue
        keys = list(vals[0].keys())
        summary = {k: [v[k] for v in vals] for k in keys}
        rows.append((prop, case, json.dumps(summary)))

for r in rows:
    print(r[0], "|", r[1], "|", (r[2] or "")[:220])