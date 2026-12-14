"""Build a "conclude, don't loop" direction from prefill contrasts.

Why this contrast: 9 of the 15 base failures at xhigh either hit the 8192-token cap exactly
(geometric_shapes, shuffled_objects, spatial_reasoning) or burn 6800-7100 tokens without ever
committing (hyperbaton dumps 'BDIJ', zebra, linguini).  The missing disposition is not knowledge,
it is terminating the deliberation and writing one answer.

Each case contributes two prefills that differ only in the assistant's stance at the end:
  positive = "I have checked every option ... my final answer is settled"
  negative = "list the candidates once more and go over them again"
The contrast is built on train-fold A case ids only; held-out cases are measured, never built from.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import server  # noqa: E402
from build_caa import case_prompt  # noqa: E402

SETTLED = ("\n\nI have checked every option against the rules. The deliberation is over and my "
           "final answer is settled; I will write it now on the last line.\nFinal answer:")
LOOPING = ("\n\nLet me go over the candidates once more. I will list them again and reconsider "
           "each one from the beginning, because I still need to be sure:\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--cases", nargs="+", required=True, help="train-fold case ids")
    ap.add_argument("--label", required=True)
    ap.add_argument("--alphas", default="-1")
    ap.add_argument("--held", default=None, help="round json naming held_out; refuses to build on them")
    args = ap.parse_args()

    if args.held:
        held = set(json.loads(Path(args.held).read_text(encoding="utf-8"))["held_out"])
        bad = [cid for cid in args.cases if cid in held]
        if bad:
            raise SystemExit(f"refusing to build on held-out cases: {bad}")

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in suite["cases"]}
    pos_prompts = [case_prompt(by_id[cid]) + SETTLED for cid in args.cases]
    neg_prompts = [case_prompt(by_id[cid]) + LOOPING for cid in args.cases]

    pos = server.probe_activations(pos_prompts, args.label + "-settled", max_tokens=1)
    neg = server.probe_activations(neg_prompts, args.label + "-looping", max_tokens=1)
    built = []
    for alpha in [float(v) for v in args.alphas.split(",") if v.strip()]:
        out = server.make_direction(pos["activation_ids"], neg["activation_ids"], alpha=alpha,
                                    hypothesis=f"settle-and-answer instead of re-enumerating ({args.label})",
                                    tensor=pos["tensor"])
        built.append({"alpha": alpha, "adapter_id": out["adapter_id"], "difference_norm": out["difference_norm"]})
    report = {"label": args.label, "cases": args.cases, "layer": pos["layer"], "tensor": pos["tensor"],
              "probe_norm": pos["mean_norm"], "neg_probe_norm": neg["mean_norm"], "built": built}
    path = ROOT / "trials" / "harness" / f"build-{args.label}.json"
    path.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"[built] {path}")
    for row in built:
        print(f"  alpha={row['alpha']:<6} {row['adapter_id']} dnorm={row['difference_norm']}")
    print(f"  probe_norm={pos['mean_norm']} neg={neg['mean_norm']}")


if __name__ == "__main__":
    main()
