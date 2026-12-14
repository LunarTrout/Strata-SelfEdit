"""Screen x10 L19 factor on the three stable-fail prefixes; report which answers flip toward gold."""
import json, struct, sys, uuid, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)

prop = json.load(open(ROOT / "trials/evolution/l19-compile-rank4.proposal.json"))
lefts, rights, rank = prop["lefts"], prop["rights"], prop["rank"]
man = json.load(open(ROOT / "trials/manifests/stable-fail-three.json"))
cases = man["groups"][0]["cases"]

sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))


def make_desc(scale):
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True); files = []
    for key, rows in (("left", lefts), ("right", rights)):
        vals = [scale * v for row in rows for v in row]
        out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
    desc = tmp / "factored.cfg"; desc.write_text(f"19 {rank} {files[0]} {files[1]}\n")
    return tmp, desc


def gold_letters(gold):
    if gold.startswith("(") : return [gold]
    return list(gold.replace(" ", ""))


for c in cases:
    prompt = c["input"]["prompt"]
    toks = tok.encode(prompt)
    gold = c["oracle"]["answer"]
    base, _ = fl.logits_for(toks)
    tmp, desc = make_desc(10.0)
    cand, _ = fl.logits_for(toks, desc); (tmp / "factored.cfg").unlink(missing_ok=True)
    # score gold as exact string prefix tokens; take max logit over its token ids
    gid = []
    for piece in (gold, " " + gold):
        gid.extend(tok.encode(piece))
    bg = max(base[t] for t in gid if 0 <= t < len(base))
    cg = max(cand[t] for t in gid if 0 <= t < len(cand))
    bt = max(range(len(base)), key=lambda i: base[i]); ct = max(range(len(cand)), key=lambda i: cand[i])
    print(json.dumps({"case": c["id"], "gold": gold, "base_top_logit": round(bg,3),
                      "cand_top_logit": round(cg,3), "gold_delta": round(cg-bg,3),
                      "argmax_changed": bt != ct}))