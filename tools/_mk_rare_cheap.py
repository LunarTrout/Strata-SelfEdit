import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/manifests/rare-mineral-portable.json", encoding="utf-8-sig"))
c = src["groups"][0]["cases"][0]
c["max_tokens"] = 6000
c["input"]["max_steps"] = 8
c["input"]["step_tokens"] = 3000
c["input"]["capture_checkpoints"] = True
src["name"] = "rare-mineral-cheap-capture"
src["budget"] = {"max_total_tokens": 20000}
src["reasoning_effort"] = "off"
src["note"] = ("Cheap capture-enabled variant of Terminal-Bench rare-mineral-allocation "
               "(arXiv 2601.11868; github.com/harbor-framework/terminal-bench-1): wall 6000, "
               "8 steps, checkpoints on, to test whether a reachable frontier case exists for contrast.")
out = ROOT / "trials/manifests/rare-mineral-cheap-capture.json"
out.write_text(json.dumps(src, indent=1), encoding="utf-8")
print(out, c["max_tokens"], c["input"]["max_steps"], c["held_out"])