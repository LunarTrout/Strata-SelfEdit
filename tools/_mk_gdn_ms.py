import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/projection/0221314ac0ec4770b73c2de5aa39be5b.proposal.json", encoding="utf-8-sig"))
out = {"rank": 1, "tensor": "blk.22.ssm_out.weight", "lefts": [src["left"]], "rights": [src["right"]]}
p = ROOT / "trials/evolution/gdn-ms-contrast.proposal.json"
p.write_text(json.dumps(out), encoding="utf-8")
print(p, "ok", len(out["lefts"][0]), len(out["rights"][0]))