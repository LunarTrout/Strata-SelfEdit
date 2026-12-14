"""Fast-loop screen of the mean_contrast direction (4a8f4e57) on real prefixes."""
import json, struct, sys, uuid, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)
prop = json.load(open(ROOT / "trials/projection/4a8f4e57b23941f59c60105240d3fbc1.proposal.json"))
L = prop["left"] if isinstance(prop["left"], list) else [prop["left"]]
R = prop["right"] if isinstance(prop["right"], list) else [prop["right"]]
rank = prop.get("rank", 1)
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))

man = json.load(open(ROOT / "trials/manifests/stable-fail-three.json"))
cases = man["groups"][0]["cases"]


def make_desc(scale):
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True); files = []
    for key, vec in (("left", L), ("right", R)):
        vals = [scale * v for v in vec]
        out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
    desc = tmp / "factored.cfg"; desc.write_text(f"19 {rank} {files[0]} {files[1]}\n")
    return tmp, desc


for c in cases:
    toks = tok.encode(c["input"]["prompt"]); gold = c["oracle"]["answer"]
    base, _ = fl.logits_for(toks)
    gid = []
    for piece in (gold, " " + gold):
        gid.extend(tok.encode(piece))
    bg = max(base[t] for t in gid if 0 <= t < len(base))
    for scale in (1.0, -1.0):
        tmp, desc = make_desc(scale)
        cand, _ = fl.logits_for(toks, desc); (tmp / "factored.cfg").unlink(missing_ok=True)
        cg = max(cand[t] for t in gid if 0 <= t < len(cand))
        bt = max(range(len(base)), key=lambda i: base[i]); ct = max(range(len(cand)), key=lambda i: cand[i])
        print(json.dumps({"case": c["id"], "scale": scale, "gold_delta": round(cg - bg, 3), "argmax_changed": bt != ct}))