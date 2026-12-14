import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "trials/projection/02359fbe3af34a7eafab271385d5b188.proposal.json"
d = json.load(open(src, encoding="utf-8-sig"))
d["tensor"] = "blk.23.attn_output.weight"
out = ROOT / "trials/evolution/effect-direction-l23.proposal.json"
out.write_text(json.dumps(d), encoding="utf-8")
print(out, d["tensor"], "gain", d["gain"], "shift", d["applied_relative_shift"])