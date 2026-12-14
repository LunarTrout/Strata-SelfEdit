"""Fast screening of candidate factors over many fresh prefixes: does the edit raise the gold answer?

Per case we tokenize the prompt plus a forced answer opener (fresh prefix only), take one base
prefill, then one prefill per candidate factor.  Reported per candidate: KL(base||cand) over the
full logit vector (applied-guard), gold logit change, rank of gold before/after, and the margin
between gold and the strongest non-gold token.  No lease, no trial, no restart.
"""
import json, math, struct, subprocess, sys, time, uuid, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SERVER = "http://127.0.0.1:8083"
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
import numpy as np
from strata_tokenizer import Tokenizer

NATIVE = ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"
tok = Tokenizer.from_gguf(str(NATIVE))


def logits(tokens, descriptor=None):
    job = uuid.uuid4().hex
    work = ROOT / "trials" / "projection" / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "margin", "mode": "logits", "tokens": tokens, "max_new": 1}
    if descriptor:
        descriptor.rename(work / "factored.cfg")
        body["arm"] = "factored"
    req = urllib.request.Request(SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        json.loads(r.read())
    path = next(iter(work.rglob("*.logits")))
    return np.frombuffer(path.read_bytes(), dtype="<f4").astype(np.float64)


def kl(a, b):
    n = min(len(a), len(b))
    pa = np.exp(a[:n] - a[:n].max()); pb = np.exp(b[:n] - b[:n].max())
    p = pa / pa.sum(); q = pb / pb.sum()
    m = p > 1e-9
    return float(np.sum(p[m] * (np.log(p[m]) - np.log(q[m] + 1e-12))))


def gold_ids(text):
    ids = []
    for piece in (text, " " + text, "\n" + text):
        ids.extend(tok.encode(piece))
    return sorted(set(i for i in ids if 0 <= i < len(tok.tokens) if tok.tokens[i]))


def rank_of(values, ids):
    top = np.argsort(values)[::-1][:50]
    positions = [int(np.where(top == i)[0][0]) for i in ids if i in set(top.tolist())]
    return min(positions) if positions else None


def stage(layer, proposal_path):
    proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8-sig"))
    rank = proposal.get("rank", 1)
    lefts = proposal.get("lefts") or [proposal["left"]]
    rights = proposal.get("rights") or [proposal["right"]]
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex
    tmp.mkdir(parents=True)
    files = []
    for key, rows in (("left", lefts), ("right", rights)):
        flat = [v for row in rows for v in row]
        out = tmp / f"f.{key}"
        out.write_bytes(struct.pack(f"<{len(flat)}f", *flat))
        files.append(out.as_posix())
    desc = tmp / "factored.cfg"
    desc.write_text(f"{layer} {rank} {files[0]} {files[1]}\n", encoding="utf-8")
    return desc


def main():
    candidates = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    cases = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    results = []
    for suite, case, gold, _wrong in cases[:limit]:
        token_file = ROOT / "trials" / "tokens" / f"screen-{case}.tokens"
        if not token_file.is_file():
            subprocess.run([sys.executable, "-X", "utf8", "tools/mk_tokens.py", suite, case,
                            "--force", "The answer is (", "--out", str(token_file)], check=True,
                           capture_output=True)
        tokens = [int(v) for v in token_file.read_text(encoding="utf-8-sig").replace(",", " ").split() if v.strip()]
        base = logits(tokens)
        ids = gold_ids(gold.split(",")[0].strip().strip("()"))
        b_rank = rank_of(base, ids)
        row = {"case": case, "layer": "-", "kl": 0.0, "gold_logit": round(float(base[ids[0]]), 3) if ids else None,
               "rank_before": b_rank}
        results.append(row)
        print(row, flush=True)
        for spec in candidates:
            desc = stage(int(spec["layer"]), spec["proposal"])
            t0 = time.time()
            cand = logits(tokens, desc)
            k = kl(base, cand)
            r = {"case": case, "layer": int(spec["layer"]), "name": spec.get("name"), "kl": round(k, 5),
                 "gold_logit": round(float(cand[ids[0]]), 3) if ids else None,
                 "d_gold": round(float(cand[ids[0]] - base[ids[0]]), 4) if ids else None,
                 "rank_after": rank_of(cand, ids), "applied": k > 1e-5,
                 "seconds": round(time.time() - t0, 2)}
            results.append(r)
            print(r, flush=True)
    out = ROOT / "tools" / "screen-results.json"
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")
    applied = [r for r in results if r.get("applied")]
    up = [r for r in applied if (r.get("d_gold") or 0) > 0]
    print(f"APPLIED {len(applied)}/{len(results)}; gold up in {len(up)}")


if __name__ == "__main__":
    main()