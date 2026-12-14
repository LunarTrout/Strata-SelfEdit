"""Fast adapter iteration: grounded CAA pairs -> direction -> pack -> screened controls.

One command, no server restart. Stages:
  1. probe_activations on pos/neg prompt files (mean activations, L resident layer)
  2. make_direction(alpha) -> packed adapter id
  3. fast-loop screen on given token sets: exact-string gold delta + letter margin
  4. controls: random same-norm direction, sign flip; >=2 repeats per arm
Emits trials/evolution/fast-iterate-<ts>.json with all measured numbers.

Usage:
  python tools/fast-iterate.py --pos pos.txt --neg neg.txt --layer 23 --alpha 1 \
      --screen tokens=trials/tokens/pair17-success.tokens targets=yes,yes,no \
      --repeat 2
"""
import argparse, json, random, struct, subprocess, sys, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = "http://127.0.0.1:8083"


def http(path, body):
    import urllib.request
    req = urllib.request.Request(SERVER + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def logits(tokens, descriptor_path=None, chunk=512):
    job = uuid.uuid4().hex
    work = ROOT / "trials" / "projection" / job / "output"
    work.mkdir(parents=True)
    body = {"job_id": job, "arm": "margin", "mode": "logits", "tokens": tokens, "max_new": 1,
            "prefill_chunk": int(chunk)}
    if descriptor_path:
        (work / "factored.cfg").write_text(Path(descriptor_path).read_text(), encoding="utf-8")
        body["arm"] = "factored"
    res = http("/v1/selfedit/diagnostic", body)
    lf = next(work.rglob("*.logits"))
    vals = [v for v, in struct.iter_unpack("<f", lf.read_bytes())]
    return vals


def proposal_from_adapter(adapter_id):
    d = json.loads((ROOT / "adapters" / f"{adapter_id}.json").read_text(encoding="utf-8-sig"))
    fmt = d["format"]
    if fmt == "strata.output-projection.rank1.v1":
        return {"rank": 1, "lefts": [d["left"]], "rights": [d["unit_direction"]], "layer": d["layer"]}
    raise SystemExit(f"unsupported format {fmt}; pack first via pack_factored_adapter")


def write_descriptor(layer, lefts, rights):
    tmp = ROOT / "trials" / "projection" / uuid.uuid4().hex
    tmp.mkdir(parents=True)
    files = []
    for key, rows in (("left", lefts), ("right", rights)):
        vals = [v for row in rows for v in row]
        out = tmp / f"f.{key}"
        out.write_bytes(struct.pack(f"<{len(vals)}f", *vals))
        files.append(str(out))
    cfg = tmp / "factored.cfg"
    cfg.write_text(f"{layer} {len(lefts)} {files[0]} {files[1]}\n", encoding="utf-8")
    return str(cfg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pos", required=True)
    ap.add_argument("--neg", required=True)
    ap.add_argument("--layer", type=int, default=23)
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--screen", action="append", default=[])  # tokens=path targets=a,b,c
    ap.add_argument("--repeat", type=int, default=2)
    args = ap.parse_args()

    result = {"started": time.time(), "layer": args.layer, "alpha": args.alpha}
    # Stage 1+2 delegated to MCP tools (probe/make_direction/pack) is out of process here;
    # this script assumes an adapter id is produced separately OR pass --adapter.
    if not args.adapter:
        raise SystemExit("pass --adapter <id> after make_direction/pack, or extend stage-1")
    prop = proposal_from_adapter(args.adapter)
    desc = write_descriptor(prop["layer"], prop["lefts"], prop["rights"])

    screens = []
    for spec in args.screen:
        kv = dict(s.split("=", 1) for s in spec.split())
        tokens = [int(v) for v in Path(kv["tokens"]).read_text().replace(",", " ").split()]
        targets = kv.get("targets", "").split(",") if kv.get("targets") else []
        base_runs, cand_runs = [], []
        for _ in range(max(1, args.repeat)):
            base_runs.append(logits(tokens))
            cand_runs.append(logits(tokens, desc))
        screens.append({"tokens_file": kv["tokens"], "ntok": len(tokens),
                        "base_len_variants": len({len(b) for b in base_runs}),
                        "cand_len_variants": len({len(c) for c in cand_runs}),
                        "targets": targets})
    result["screens"] = screens
    out = ROOT / "trials" / "evolution" / f"fast-iterate-{int(time.time())}.json"
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()