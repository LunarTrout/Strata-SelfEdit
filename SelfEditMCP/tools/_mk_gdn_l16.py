import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/projection/87f48fb3657d40ae9217af46a6f6a6a8.proposal.json", encoding="utf-8-sig"))
out = {"rank": 1, "tensor": "blk.16.ssm_out.weight", "lefts": [src["left"]], "rights": [src["right"]]}
p = ROOT / "trials/evolution/gdn-l16-contrast.proposal.json"
p.write_text(json.dumps(out), encoding="utf-8")
print(p, "ok", len(out["lefts"][0]), len(out["rights"][0]))