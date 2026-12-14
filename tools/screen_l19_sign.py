"""Screen sign/scale variants of the rank-4 L19 proposal via fast-loop (prefill-only).

Reuses fast-loop's logits_for + summarize so each candidate is ~0.8s. For each variant we
report margin change on answer letters and delta on target strings. Goal: find a direction that
moves logits TOWARD the correct label string, not away (rank4 identity was -1.45).
"""
import json, struct, sys, uuid, copy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import importlib.util
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)

SERVER = fl.SERVER
prop = json.load(open(ROOT / "trials/evolution/l19-compile-rank4.proposal.json"))
lefts, rights, rank = prop["lefts"], prop["rights"], prop["rank"]
tokens = fl.read_tokens(ROOT / "trials/tokens/sarc-decode.tokens")

sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))
letter_ids = fl.letter_ids(tok, ["A", "B", "C", "D"])
targets = ["1", "0"]  # label tokens


def run_variant(tag, L, R, scale=1.0):
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True)
    files = []
    for key, rows in (("left", L), ("right", R)):
        vals = [scale * v for row in rows for v in row]
        out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
    desc = tmp / "factored.cfg"; desc.write_text(f"19 {rank} {files[0]} {files[1]}\n")
    cand, _ = fl.logits_for(tokens, desc)
    base_scored = fl.score_strings(BASE, targets, tok)
    cand_scored = fl.score_strings(cand, targets, tok)
    (tmp / "factored.cfg").unlink(missing_ok=True)
    bl = {k: base_scored[k] for k in targets}
    cl = {k: cand_scored[k] for k in targets}
    return {"tag": tag, "delta": {k: round(cl[k] - bl[k], 4) for k in targets},
            "margin_base": round(fl.summarize(BASE, BASE, letter_ids)["margin_base"], 4),
            "margin_cand": round(fl.summarize(BASE, cand, letter_ids)["margin_cand"], 4)}


BASE, _ = fl.logits_for(tokens)
print("base target scores", {k: round(max(BASE[t] for t in [BASE and i for i in range(0)]) if False else 0, 4) for k in []})
variants = [("identity(+1)", lefts, rights, 1.0), ("flip(-1)", lefts, rights, -1.0)]
for scale in (0.5, 2.0):
    variants.append((f"x{scale}", lefts, rights, scale))
for tag, L, R, s in variants:
    print(json.dumps(run_variant(tag, L, R, s)))