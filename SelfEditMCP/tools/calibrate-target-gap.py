"""Calibrate the prefill-only target-gap predictor against known archive verdicts.

For each case we score the gold answer string against its typical wrong answer at a forced
opener, then measure the gap change under candidate factors (one prefill each).  A candidate is
predicted helpful when the gold-minus-wrong gap increases on cases the model failed and does not
collapse elsewhere.  Output is a CSV-friendly table so several candidates can be screened in
seconds instead of full trials.
"""
import json, struct, subprocess, sys, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SERVER = "http://127.0.0.1:8083"
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer

NATIVE = ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"
tokenizer = Tokenizer.from_gguf(str(NATIVE))


import math


def kl_full(base, cand):
    """KL(base||cand) over the whole dumped logit vector: a universal applied-shift metric."""
    import numpy as np
    n = min(len(base), len(cand))
    a = np.asarray(base[:n], dtype=np.float64)
    b = np.asarray(cand[:n], dtype=np.float64)
    pa = np.exp(a - a.max())
    pb = np.exp(b - b.max())
    p = pa / pa.sum()
    q = pb / pb.sum()
    mask = p > 1e-9
    return round(float(np.sum(p[mask] * (np.log(p[mask]) - np.log(q[mask] + 1e-12))), ), 5)


def score(values, text):
    ids = []
    for piece in (text, " " + text):
        ids.extend(tokenizer.encode(piece))
    return max([values[i] for i in ids if 0 <= i < len(values)] or [-1e9])


def logits(tokens, descriptor=None):
    job = uuid.uuid4().hex
    work = ROOT / "trials" / "projection" / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "margin", "mode": "logits", "tokens": tokens, "max_new": 1}
    if descriptor:
        descriptor.rename(work / "factored.cfg")
        body["arm"] = "factored"
    import urllib.request
    req = urllib.request.Request(SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        json.loads(r.read())
    path = next(iter(work.rglob("*.logits")))
    values = [v for v, in struct.iter_unpack("<f", path.read_bytes())]
    return values


def stage(layer, proposal_path):
    proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    rank = proposal.get("rank", 1)
    lefts = proposal.get("lefts") or [proposal["left"]]
    rights = proposal.get("rights") or [proposal["right"]]
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex
    tmp.mkdir(parents=True)
    files = []
    for key, rows in (("left", lefts), ("right", rights)):
        out = tmp / f"f.{key}"
        out.write_bytes(struct.pack(f"<{len([v for row in rows for v in row])}f", *[v for row in rows for v in row]))
        files.append(out.as_posix())
    desc = tmp / "factored.cfg"
    desc.write_text(f"{layer} {rank} {files[0]} {files[1]}\n", encoding="utf-8")
    return desc


CASES = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig")) if len(sys.argv) > 2 else [
    ("bbeh-hard", "word_sorting-0", "2", "4"),
    ("bbeh23", "dyck_languages-0", "11", "10"),
    ("bbeh23", "boardgame_qa-0", "disproved", "proved")]
CANDIDATES = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))

rows = []
for suite, case, gold, wrong in CASES:
    token_file = ROOT / "trials" / "tokens" / f"{case}-gap.tokens"
    if not token_file.is_file():
        subprocess.run([sys.executable, "-X", "utf8", "tools/mk_tokens.py", suite, case,
                        "--force", "The answer is (", "--out", str(token_file)], check=True,
                       capture_output=True)
    tokens = [int(v) for v in token_file.read_text(encoding="utf-8-sig").replace("\n", " ").replace(",", " ").split() if v.strip()]
    base = logits(tokens)
    bg, bw = score(base, gold), score(base, wrong)
    rows.append({"case": case, "cand": "base", "layer": "-", "gap": round(bg - bw, 4), "applied": True})
    print(rows[-1], flush=True)
    usable = []
    for spec in CANDIDATES:
        layer, path = spec["layer"], spec["proposal"]
        desc = stage(layer, path)
        t0 = time.time()
        cand = logits(tokens, desc)
        cg, cw = score(cand, gold), score(cand, wrong)
        row = {"case": case, "cand": spec.get("name", f"{layer}"), "layer": layer,
               "gap": round(cg - cw, 4), "d_gap": round((cg - cw) - (bg - bw), 4),
               "kl_full": kl_full(base, cand),
               "applied": kl_full(base, cand) > 1e-5,
               "seconds": round(time.time() - t0, 2)}
        rows.append(row)
        if row["applied"]:
            usable.append(row)
        print(row, flush=True)

print("APPLIED rows:", [(r['case'], r['cand'], r['kl_full'], r['d_gap']) for r in usable])

Path(ROOT / "tools" / "calibration-gap.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")