import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/projection/2081a960e43344a3b03e7d5a82216e0e.proposal.json", encoding="utf-8-sig"))
out = {"rank": 1, "tensor": "blk.22.ssm_out.weight", "lefts": [src["left"]], "rights": [src["right"]]}
p = ROOT / "trials/evolution/gdn-l22-contrast.proposal.json"
p.write_text(json.dumps(out), encoding="utf-8")
print(p, "left_dim", len(out["lefts"][0]), "right_dim", len(out["rights"][0]))