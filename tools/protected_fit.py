"""Repeatable protected-contrast builder: pairs + protected row -> fitted proposal -> packed adapter spec.

Why this exists: lessons 335-340 measured that a hand contrast without protection breaks states that already
resolve correctly (loss on time_arithmetic-1), while the same fit with a protected passing state outside the
test set is harmless and slightly cheaper (+185..+1213 tokens on joint pass). This script makes that recipe
one command so the next candidate costs minutes instead of a manual chain, and it refuses to emit an adapter
when the offline gates say the signal is noise (lesson 332/335).

Usage:
    python tools/protected_fit.py --pairs trials/logic-fork/gold-wrong-pairs-l39.json \
        --protected trials/projection/<id>/output/00-base.before.f32 \
        --tensor blk.39.attn_output.weight --out trials/logic-fork/candidate.json

The script never touches the engine: it only reads captured artifacts and writes proposal/adapter inputs.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import projection_tools as pt  # noqa: E402


def build(pairs_path: str, protected: list[str], tensor: str, out_path: str,
          rank: int = 1, ridge: float = 0.1, protection: float = 10.0,
          input_format: str = "fp16", min_rho: float = 0.05) -> dict:
    pairs = json.loads((ROOT / pairs_path).read_text(encoding="utf-8-sig"))["pairs"]
    if len(pairs) < 1:
        raise ValueError("No contrast pairs supplied.")
    stats = pt.paired_contrast_stats(pairs, input_format=input_format)
    preflight = pt.preflight_falsify(pairs, protected[:2] or [pairs[0]["source"]], input_format=input_format)
    gates = {
        "rho": stats["rho"],
        "kappa": stats["kappa"],
        "stats_verdict": stats["verdict"],
        "preflight_verdict": preflight["verdict"],
        "loo": preflight["loo_relative"],
        "shuffled_null": preflight["shuffled_null"],
    }
    # Lesson 332/335: below this coherence the fitted direction is effectively random in 2048 dimensions.
    if stats["rho"] < min_rho:
        gates["decision"] = "refuse: contrast directions are incoherent"
        return {"gates": gates, "proposal": None}

    fit = pt.fit_projection_adapter(pairs=pairs, protected=protected, rank=rank, ridge=ridge,
                                    protection=protection, input_format=input_format)
    proposal_path = pathlib.Path(fit["proposal_path"])
    doc = json.loads(proposal_path.read_text(encoding="utf-8-sig"))
    doc["tensor"] = tensor
    staged = proposal_path.with_suffix(".protected.proposal.json")
    staged.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    gates["decision"] = "accept: fit with protection"
    gates["fit_relative_error"] = fit["fit_relative_error"]
    gates["protected_shift_rms"] = fit["protected_shift_rms"]
    result = {"gates": gates, "proposal": str(staged.relative_to(ROOT)).replace("\\", "/"),
              "adapter_request": {"entries": [{"proposal": gates and str(staged.relative_to(ROOT)).replace("\\", "/"),
                                               "scale": 1}], "tensor": tensor}}
    (ROOT / out_path).write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--protected", nargs="*", default=[])
    ap.add_argument("--tensor", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rank", type=int, default=1)
    ap.add_argument("--ridge", type=float, default=0.1)
    ap.add_argument("--protection", type=float, default=10.0)
    ap.add_argument("--input-format", default="fp16")
    ap.add_argument("--min-rho", type=float, default=0.05)
    args = ap.parse_args()
    result = build(args.pairs, args.protected, args.tensor, args.out, rank=args.rank, ridge=args.ridge,
                   protection=args.protection, input_format=args.input_format, min_rho=args.min_rho)
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())