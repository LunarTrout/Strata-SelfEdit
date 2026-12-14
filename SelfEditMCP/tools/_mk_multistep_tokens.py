import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "bench/bbeh23.json", encoding="utf-8-sig"))
c = [x for x in d["cases"] if x["id"] == "multistep_arithmetic-0"][0]
txt = ROOT / "trials/tokens/multistep-task.txt"
txt.write_text(c["input"], encoding="utf-8")
r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/mk-tokens-from-text.py"),
                    str(txt), "--out", str(ROOT / "trials/tokens/multistep-task.tokens")],
                   capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip()[:200], r.stderr.strip()[:200])
tok = (ROOT / "trials/tokens/multistep-task.tokens").read_text().replace(",", " ").split()
print("tokens:", len(tok), "target:", c["target"])