import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out_props = []
# 1) existing effect-direction proposal (base vs patch states)
p1 = ROOT / "trials/evolution/effect-direction-l23-v2.proposal.json"
d1 = json.load(open(p1, encoding="utf-8-sig"))
out_props.append({"rank": 1, "tensor": d1["tensor"], "lefts": d1["lefts"], "rights": d1["rights"]})
# 2) finalization contrast adapter -> dense rank-1 proposal
d2 = json.load(open(ROOT / "adapters/f31183d007d06db7f82f21cc.json", encoding="utf-8-sig"))
u = [0.0] * d2["output_dim"]
for i, v in d2["unit_direction"]:
    u[int(i)] = float(v)
out_props.append({"rank": 1, "tensor": d2["tensor"], "lefts": [u], "rights": [u]})
combined = {"rank": 2, "tensor": d1["tensor"], "lefts": [row["lefts"][0] for row in out_props],
            "rights": [row["rights"][0] for row in out_props]}
p = ROOT / "trials/evolution/rank2-composed.proposal.json"
p.write_text(json.dumps(combined), encoding="utf-8")
print(p, "rank", combined["rank"], "left_dim", len(combined["lefts"][0]), "right_dim", len(combined["rights"][0]))