"""CAA-style forge, step 1: does a mean-difference direction (solved trace vs failing
trace) move the answer margin of the failing case at all?

Cheap: two probe_activations runs + make_direction + two answer_margin reads.  No
generations.  If the margin does not move, the whole cheap pipeline is dead and the
expensive projection path is the only one worth running.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin"))
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer  # noqa: E402
from episode_harness import MCPClient     # noqa: E402

tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))
P = ROOT / "trials/projection"


def text_of(name):
    raw = (P / name).read_text(encoding="utf-8").strip()
    if raw.startswith("["):
        ids = json.loads(raw)
    else:
        ids = [int(x) for x in raw.replace("\n", ",").split(",") if x.strip()]
    if isinstance(ids, dict):
        ids = ids.get("tokens")
    return tok.decode(ids)


donor = text_of("donor_correct0.tokens")
fail = text_of("max_ex0.tokens")
print("donor chars", len(donor), "| tail:", repr(donor[-160:]), flush=True)
print("fail  chars", len(fail), "| tail:", repr(fail[-160:]), flush=True)

client = MCPClient(ROOT / "server.py")
client.initialize()


def call(name, args):
    res = client.call(name, args)
    return res.get("result", res)


def margin(tag):
    m = call("answer_margin", {"tokens_file": str(P / "max_ex0.tokens"), "letters": ["E", "D"]})
    lg = (m or {}).get("letter_logits") or {}
    print(f"[{tag:8s}] E={lg.get('E')} D={lg.get('D')} gap={(lg.get('E') or 0) - (lg.get('D') or 0):.3f}", flush=True)
    return lg


base = margin("base")

pos = call("probe_activations", {"prompts": [donor], "label": "caa-pos", "max_tokens": 1})
neg = call("probe_activations", {"prompts": [fail], "label": "caa-neg", "max_tokens": 1})
print("pos ->", json.dumps(pos, ensure_ascii=False)[:300], flush=True)
print("neg ->", json.dumps(neg, ensure_ascii=False)[:300], flush=True)


def ids_of(res):
    for key in ("activation_ids", "ids", "activations", "stored"):
        v = res.get(key)
        if v:
            return v if isinstance(v, list) else [v]
    raise SystemExit("no ids in " + json.dumps(res)[:400])


pos_ids, neg_ids = ids_of(pos), ids_of(neg)
saved = json.loads(Path("trials/projection/library.json").read_text(encoding="utf-8"))
before = {e["name"] for e in saved["entries"]}
for alpha in (1.0, 2.0, 4.0):
    d = call("make_direction", {"positive_ids": pos_ids, "negative_ids": neg_ids, "alpha": alpha,
                                "hypothesis": "solved-vs-failing trace direction should commit the model to the correct branch"})
    print("make_direction ->", json.dumps(d, ensure_ascii=False)[:300], flush=True)
    prop = d.get("proposal") or d.get("proposal_id") or d.get("id")
    layer = d.get("layer", d.get("tensors", [{}])[0].get("layer") if isinstance(d.get("tensors"), list) else None)
    if prop is None:
        raise SystemExit("no proposal id")
    for lay in ([layer] if isinstance(layer, int) else [1, 2, 3, 4, 5, 6]):
        a = call("apply_factored_live", {"proposal": prop, "layer": lay, "enable": True})
        if a.get("error"):
            print("  apply layer", lay, "err", a["error"][:120], flush=True)
            continue
        lg = margin(f"a{alpha}L{lay}")
        call("apply_factored_live", {"proposal": prop, "layer": lay, "enable": False})

after = margin("restored")
print("delta E-first:", (after.get("E") or 0) - (base.get("E") or 0), flush=True)
