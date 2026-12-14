import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "trials/projection/c6d203b3f7d947dc9516c3c17f9e6b03.proposal.json"
d = json.load(open(p, encoding="utf-8-sig"))
print("keys:", list(d.keys()))
for k, v in d.items():
    if isinstance(v, list):
        print(k, "len", len(v), "inner", (len(v[0]) if v and isinstance(v[0], list) else type(v[0]).__name__))
    else:
        print(k, "=", str(v)[:100])
out = {"rank": 1, "tensor": "blk.23.attn_output.weight",
       "lefts": d.get("lefts") or [d["left"]], "rights": d.get("rights") or [d["right"]]}
q = ROOT / "trials/evolution/fit-l23-decode.proposal.json"
q.write_text(json.dumps(out), encoding="utf-8")
print("wrote", q, "left_dim", len(out["lefts"][0]), "right_dim", len(out["rights"][0]))