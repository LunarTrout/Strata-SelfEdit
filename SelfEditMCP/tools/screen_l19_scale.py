"""Scale sweep: find a multiplier whose multi-run target-delta exceeds the noise band (>~1)."""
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
targets = ["1", "0"]; R = 3
base, _ = fl.logits_for(tokens)


def sc(cand):
    b = fl.score_strings(base, targets, tok); c = fl.score_strings(cand, targets, tok)
    return {k: c[k] - b[k] for k in targets}

rows = []
for scale in (2.0, 3.0, 6.0, 10.0):
    d = {"1": [], "0": []}
    for _ in range(R):
        tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex; tmp.mkdir(parents=True); files = []
        for key, rows_ in (("left", lefts), ("right", rights)):
            vals = [scale * v for row in rows_ for v in row]
            out = tmp / f"f.{key}"; out.write_bytes(struct.pack(f"<{len(vals)}f", *vals)); files.append(out.as_posix())
        desc = tmp / "factored.cfg"; desc.write_text(f"19 {rank} {files[0]} {files[1]}\n")
        cand, _ = fl.logits_for(tokens, desc); s = sc(cand)
        d["1"].append(s["1"]); d["0"].append(s["0"]); (tmp / "factored.cfg").unlink(missing_ok=True)
    rows.append({"scale": scale, "d1_mean": round(statistics.mean(d["1"]), 3),
                 "d1_sd": round(statistics.pstdev(d["1"]), 3), "exceeds_1": abs(statistics.mean(d["1"])) > 1.0})
print(json.dumps(rows, indent=1))