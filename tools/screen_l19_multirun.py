"""Multi-run screen: average each sign/scale variant over R prefill runs to separate signal from noise.

fast-loop is ~0.8s/candidate, so R=4 costs ~3s/variant. Report mean and spread of target delta
per variant. A candidate is only worth a paired-trial if its mean target-delta exceeds the
one-run noise band (~0.7-1.25) consistently across repeats.
"""
import json, struct, sys, uuid, statistics, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)

prop = json.load(open(ROOT / "trials/evolution/l19-compile-rank4.proposal.json"))
lefts, rights, rank = prop["lefts"], prop["rights"], prop["rank"]
tokens = fl.read_tokens(ROOT / "trials/tokens/sarc-decode.tokens")
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(str(ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))
targets = ["1", "0"]
R = 4


def score(BASE, cand):
    b = fl.score_strings(BASE, targets, tok)
    c = fl.score_strings(cand, targets, tok)
    return {k: c[k] - b[k] for k in targets}


base, _ = fl.logits_for(tokens)
rows = []
for tag, scale in [("identity(+1)", 1.0), ("flip(-1)", -1.0), ("x0.5(+)", 0.5), ("x0.5(-)", -0.5)]:
    deltas = {"1": [], "0": []}
    for _ in range(R):
        tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True)
        files = []
        for key, rows_ in (("left", lefts), ("right", rights)):
            vals = [scale * v for row in rows_ for v in row]
            out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
        desc = tmp / "factored.cfg"; desc.write_text(f"19 {rank} {files[0]} {files[1]}\n")
        cand, _ = fl.logits_for(tokens, desc)
        d = score(base, cand)
        deltas["1"].append(d["1"]); deltas["0"].append(d["0"])
        (tmp / "factored.cfg").unlink(missing_ok=True)
    rows.append({"tag": tag, "scale": scale,
                 "d1_mean": round(statistics.mean(deltas["1"]), 4), "d1_sd": round(statistics.pstdev(deltas["1"]), 4),
                 "d0_mean": round(statistics.mean(deltas["0"]), 4), "d0_sd": round(statistics.pstdev(deltas["0"]), 4)})
print(json.dumps(rows, indent=1))