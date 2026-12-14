import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "trials/projection/02359fbe3af34a7eafab271385d5b188.proposal.json"
d = json.load(open(src, encoding="utf-8-sig"))
out_prop = {
    "rank": 1,
    "tensor": "blk.23.attn_output.weight",
    "lefts": [d["left"]],
    "rights": [d["right"]],
}
p = ROOT / "trials/evolution/effect-direction-l23-v2.proposal.json"
p.write_text(json.dumps(out_prop), encoding="utf-8")
print(p, "lefts", len(out_prop["lefts"]), len(out_prop["lefts"][0]), "rights", len(out_prop["rights"][0]))