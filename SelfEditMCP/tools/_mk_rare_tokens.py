import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
man = json.load(open(ROOT / "trials/manifests/rare-mineral-cheap-capture-v2.json", encoding="utf-8-sig"))
task = man["groups"][0]["cases"][0]["input"]["task"]
txt = ROOT / "trials/tokens/rare-mineral-task.txt"
txt.write_text(task, encoding="utf-8")
cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/mk-tokens-from-text.py"), str(txt),
       "--out", str(ROOT / "trials/tokens/rare-mineral-task.tokens")]
r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip()[:300], r.stderr.strip()[:300])
tok = (ROOT / "trials/tokens/rare-mineral-task.tokens").read_text().replace(",", " ").split()
print("tokens:", len(tok))