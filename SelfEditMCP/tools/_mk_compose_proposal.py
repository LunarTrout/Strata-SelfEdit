import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = json.load(open(ROOT / "trials/projection/698f8309604800adf3deff40973979be1303d5ac0145d515d8219515850f0f68.proposal.json", encoding="utf-8-sig"))
print("keys:", list(src.keys()))
lefts = src.get("lefts") or [src["left"]]
rights = src.get("rights") or [src["right"]]
out = {"rank": len(lefts), "tensor": "blk.23.attn_output.weight", "lefts": lefts, "rights": rights}
p = ROOT / "trials/evolution/compose-frob2.proposal.json"
p.write_text(json.dumps(out), encoding="utf-8")
print(p, "rank", out["rank"], "left_dim", len(lefts[0]), "right_dim", len(rights[0]))