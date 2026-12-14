import json, struct, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/fast-loop.py"),
       "--tokens", str(ROOT / "trials/tokens/pair17-fail.tokens"),
       "--targets", "yes,no", "--layer", "23",
       "--proposal", str(ROOT / "trials/evolution/l19-gentle.proposal.json")]
# base-only: run fast-loop 4 times, take margin_base/delta from base prefill each time
rows = []
for i in range(4):
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    d = json.loads(out.stdout)
    c = d["candidates"][0]
    tg = c["target"]
    rows.append({"run": i, "base_yes": tg["base"]["yes"], "base_no": tg["base"]["no"],
                 "margin_b": c["margin_base"], "kl": c["kl"]})
print(json.dumps(rows, indent=1))
ys = [r["base_yes"] for r in rows]; ns = [r["base_no"] for r in rows]
print("base_yes spread:", round(max(ys)-min(ys), 4), "base_no spread:", round(max(ns)-min(ns), 4))