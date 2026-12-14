import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/manifests/rare-mineral-cheap-capture.json", encoding="utf-8-sig"))
g = src["groups"][0]
g["defaults"]["driver"] = {"id": "pi_workspace", "version": "1"}
for c in g["cases"]:
    c["driver"] = {"id": "pi_workspace", "version": "1"}
src["name"] = "rare-mineral-cheap-capture-v2"
src["note"] = ("v2: driver pi_workspace (trial 54d10c9b with this driver produced checkpoints 0-5; "
               "v1 with driver 'workspace' returned empty checkpoints despite capture_checkpoints=true).")
out = ROOT / "trials/manifests/rare-mineral-cheap-capture-v2.json"
out.write_text(json.dumps(src, indent=1), encoding="utf-8")
print(out, g["defaults"]["driver"], [(c["id"], c["max_tokens"], c["held_out"]) for c in g["cases"]])