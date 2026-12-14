"""Screen packed adapters' factor directions on real stable-fail prefixes; report gold_delta."""
import json, struct, sys, uuid, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))

man = json.load(open(ROOT / "trials/manifests/stable-fail-three.json"))
cases = man["groups"][0]["cases"]
prefixes = {c["id"]: (tok.encode(c["input"]["prompt"]), c["oracle"]["answer"]) for c in cases}


def load_component(comp):
    ref = comp.get("proposal_ref")
    if not ref:
        return None
    p = ROOT / ref
    if not p.exists():
        return None
    prop = json.load(open(p))
    L = prop.get("lefts") or [prop.get("left")]
    R = prop.get("rights") or [prop.get("right")]
    return comp.get("layer"), prop.get("rank", len(L)), L, R


def screen(adapter_path, scale=1.0):
    d = json.load(open(adapter_path))
    outs = {}
    for comp in d.get("components", []):
        got = load_component(comp)
        if not got:
            continue
        layer, rank, L, R = got
        tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True); files = []
        for key, vecs in (("left", L), ("right", R)):
            vals = [scale * v for row in vecs for v in row]
            out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
        desc = tmp / "factored.cfg"; desc.write_text(f"{layer} {rank} {files[0]} {files[1]}\n")
        for cid, (toks, gold) in prefixes.items():
            base, _ = fl.logits_for(toks)
            cand, _ = fl.logits_for(toks, desc)
            gid = []
            for piece in (gold, " " + gold):
                gid.extend(tok.encode(piece))
            bg = max(base[t] for t in gid if 0 <= t < len(base))
            cg = max(cand[t] for t in gid if 0 <= t < len(cand))
            outs[cid] = round(cg - bg, 3)
        (tmp / "factored.cfg").unlink(missing_ok=True)
    return d.get("components", [{}])[0].get("layer"), outs


import glob
adapters = sorted(glob.glob(str(ROOT / "adapters" / "*.json")))[:8]
for a in adapters:
    try:
        layer, outs = screen(a)
        print(Path(a).stem[:12], "L=", layer, outs)
    except Exception as e:
        print(Path(a).stem[:12], "ERR", str(e)[:60])