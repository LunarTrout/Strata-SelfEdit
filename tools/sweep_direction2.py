"""Sweep2: scale x layer, selected by gold logprob on train cases only."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import projection_tools as pt  # noqa: E402
import server  # noqa: E402
from tools.mk_tokens import load_tokenizer  # noqa: E402

TRAIN = ("word_sorting-0", "time_arithmetic-0", "web_of_lies-0")
LAYERS = ("blk.23.attn_output.weight", "blk.31.attn_output.weight", "blk.39.attn_output.weight")
SCALES = (0.05, 0.1, 0.25)


def main():
    tok = load_tokenizer()
    bench = json.loads((ROOT / "bench/bbeh-hard.json").read_text(encoding="utf-8-sig"))
    cases = {c["id"]: c for c in bench["cases"]}
    base = {}
    for cid in TRAIN:
        entry = cases[cid]
        prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
        base[cid] = pt.score_sequence_logprobs(tok.encode(prompt)[:400], tok.encode("\n" + str(entry["target"])))["logprob"]

    doc = json.loads((ROOT / "trials/projection/f50e9df014194eea8d0a63c26da47dca.proposal.json").read_text(encoding="utf-8-sig"))
    left = np.asarray(doc["left"], dtype=float).tolist()
    right = np.asarray(doc["right"], dtype=float).tolist()

    best = None
    for tensor in LAYERS:
        tag = tensor.split(".")[1]
        for scale in SCALES:
            proposal = {"kind": "sweep2", "rank": 1, "tensor": tensor,
                        "lefts": [[scale * value for value in left]], "rights": [right]}
            path = ROOT / "trials" / "projection" / f"sweep2-{tag}-{scale}.proposal.json"
            path.write_text(json.dumps(proposal, ensure_ascii=False), encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            packed = server.pack_factored_adapter(entries=[{"proposal": rel, "scale": 1}],
                                                 hypothesis=f"Sweep2 {tensor} scale {scale}")
            adapter_id = packed["adapter_id"]
            deltas = []
            for cid in TRAIN:
                entry = cases[cid]
                prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
                lp = pt.score_sequence_logprobs(tok.encode(prompt)[:400], tok.encode("\n" + str(entry["target"])),
                                               adapter_id=adapter_id)["logprob"]
                deltas.append(lp - base[cid])
            mean = round(sum(deltas) / len(deltas), 4)
            print(json.dumps({"tensor": tensor, "scale": scale, "adapter": adapter_id, "train_mean": mean}))
            if best is None or mean > best["train_mean"]:
                best = {"train_mean": mean, "tensor": tensor, "scale": scale, "adapter": adapter_id}
    (ROOT / "trials" / "logic-fork" / "sweep2-best.json").write_text(json.dumps(best, indent=1), encoding="utf-8")
    print("BEST " + json.dumps(best))


if __name__ == "__main__":
    main()