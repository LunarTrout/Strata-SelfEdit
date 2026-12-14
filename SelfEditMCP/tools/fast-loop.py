"""Fast prefill-only iteration loop: one base prefill + one prefill per candidate factor.

No lease, no trial bundle, no server restart: the engine reads a factored descriptor at the
request boundary, so each candidate costs one prefill.  Metrics per candidate (cheap predictors):
argmax change on the answer letter set, margin delta, KL(base||cand), cosine of logit vectors.

Usage: python tools/fast-loop.py --tokens <tokens.txt> --letters A,B,C,D \
       --candidate layer=23 proposal=path.json [--candidate ...] [--repeat 1]
"""
import argparse, json, math, re, struct, sys, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SERVER = "http://127.0.0.1:8083"


def read_tokens(path):
    raw = Path(path).read_text(encoding="utf-8").replace("\n", "").strip()
    if "," in raw:
        return [int(v) for v in raw.split(",") if v.strip()]
    return [int(v) for v in raw.replace(" ", ",").split(",") if v.strip()]


def letter_ids(tokenizer, letters):
    scored = {}
    for letter in letters:
        ids = []
        for text in (" " + letter, letter):
            ids.extend(tokenizer.encode(text))
        scored[letter] = ids
    return scored


def logits_for(tokens, descriptor=None, tag="run", chunk=None):
    job = uuid.uuid4().hex
    work = ROOT / "trials" / "projection" / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "margin", "mode": "logits", "tokens": tokens, "max_new": 1}
    if chunk:
        body["prefill_chunk"] = int(chunk)
    if descriptor is not None:
        descriptor.rename(work / "factored.cfg")
        body["arm"] = "factored"
    import urllib.request
    request = urllib.request.Request(SERVER + "/v1/selfedit/diagnostic", json.dumps(body).encode(),
                                    {"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=300) as response:
        result = json.loads(response.read())
    path = work / f"{tag}.logits"
    for candidate in list(work.rglob("*.logits")):
        path = candidate
        break
    values = [v for v, in struct.iter_unpack("<f", path.read_bytes())]
    if descriptor is not None:
        (work / "factored.cfg").unlink(missing_ok=True)
    return values, result.get("engine_pid")


def score_strings(values, strings, tokenizer):
    """Max logit over each candidate answer string (exact-string scoring)."""
    out = {}
    for text in strings:
        ids = []
        for piece in (text, " " + text):
            ids.extend(tokenizer.encode(piece))
        out[text] = max([values[i] for i in ids if 0 <= i < len(values)] or [-1e9])
    return out


def summarize(base, cand, scored, target=None):
    keys = list(scored)
    bl = {k: max(base[t] for t in scored[k] if 0 <= t < len(base)) for k in keys}
    cl = {k: max(cand[t] for t in scored[k] if 0 <= t < len(cand)) for k in keys}
    bt = max(keys, key=lambda k: bl[k])
    ct = max(keys, key=lambda k: cl[k])
    bsorted = sorted(bl.values(), reverse=True)
    cs = sum(math.exp(v) for v in bl.values())
    bprob = {k: math.exp(v) / cs for k, v in bl.items()}
    cs2 = sum(math.exp(v) for v in cl.values())
    cprob = {k: math.exp(v) / cs2 for k, v in cl.items()}
    kl = sum(bprob[k] * (math.log(bprob[k] + 1e-12) - math.log(cprob[k] + 1e-12)) for k in keys)
    dot = sum(bl[k] * cl[k] for k in keys)
    nb = math.sqrt(sum(v * v for v in bl.values()))
    nc = math.sqrt(sum(v * v for v in cl.values()))
    return {"base_top": bt, "cand_top": ct, "changed": bt != ct,
            "margin_base": round(bsorted[0] - bsorted[1], 4),
            "margin_cand": round(cs and (csorted := sorted(cl.values(), reverse=True))[0] - csorted[1], 4),
            "kl": round(kl, 5), "cos": round(dot / (nb * nc), 6),
            **({"target": target} if target is not None else {}) }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tokens", required=True)
    parser.add_argument("--letters", default="A,B,C,D")
    parser.add_argument("--layer", action="append", type=int, default=[])
    parser.add_argument("--proposal", action="append", default=[])
    parser.add_argument("--targets", default="", help="comma-separated exact answer strings to score")
    parser.add_argument("--chunk", type=int, default=0)
    args = parser.parse_args()

    tokens = read_tokens(args.tokens)
    letters = [c for c in args.letters.split(",") if c]
    sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))
    from strata_tokenizer import Tokenizer
    native = ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"
    tokenizer = Tokenizer.from_gguf(str(native))
    scored = letter_ids(tokenizer, letters)
    targets = [t for t in args.targets.split(",") if t]

    t0 = time.time()
    base, pid = logits_for(tokens, chunk=args.chunk)
    base_time = time.time() - t0
    target_scored = score_strings(base, targets, tokenizer) if targets else {}
    results = []
    for layer, path in zip(args.layer, args.proposal):
        proposal = json.loads(Path(path).read_text(encoding="utf-8"))
        rank, lefts, rights = proposal.get("rank", 1), proposal.get("lefts") or [proposal["left"]], proposal.get("rights") or [proposal["right"]]
        tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex
        tmp.mkdir(parents=True)
        files = []
        for key, rows in (("left", lefts), ("right", rights)):
            values = [v for row in rows for v in row]
            out = tmp / f"f.{key}"
            out.write_bytes(struct.pack(f"<{len(values)}f", *values))
            files.append(out.as_posix())
        descriptor = tmp / "factored.cfg"
        descriptor.write_text(f"{layer} {rank} {files[0]} {files[1]}\n", encoding="utf-8")
        t1 = time.time()
        cand, _ = logits_for(tokens, descriptor, chunk=args.chunk)
        cand_target = score_strings(cand, targets, tokenizer) if targets else {}
        row = summarize(base, cand, scored,
                        target={"base": {k: round(v, 4) for k, v in target_scored.items()},
                                "cand": {k: round(v, 4) for k, v in cand_target.items()},
                                "delta": {k: round(cand_target[k] - target_scored[k], 4) for k in targets}} if targets else None)
        row.update({"layer": int(layer), "seconds": round(time.time() - t1, 2)})
        results.append(row)
    print(json.dumps({"engine_pid": pid, "base_time_s": round(base_time, 2),
                      "tokens": len(tokens), "letters": letters, "candidates": results}, indent=1))


if __name__ == "__main__":
    main()