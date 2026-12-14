"""Answer-style contrast round: a direction that encodes "answer now, tightly" vs "ramble".

Why this hypothesis and not another solved/failed contrast: the base model's xhigh failures on
bbeh23 are dominated by two shapes -- hitting the 8192-token cap mid-reasoning, and dumping a list
of candidates into the answer slot ('BCDIJ', 'AB, AC, AC').  Both are dispositions, not knowledge
gaps, so the edit under test is a disposition: the prefill state under a tight-answer instruction
minus the prefill state under a think-long instruction, on the same case texts.

The contrast is built ONLY from the train fold's case ids so the held-out fold stays held out.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from build_caa import case_prompt  # noqa: E402

TIGHT = ("\n\nReply with only the final answer: one line, no preamble, no bold, "
         "no alternatives, no restating the question.")
LOOSE = ("\n\nThink out loud at length. Explore every alternative, re-derive each step, "
         "double-check the reasoning several times, and only then state the answer.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--train-fold", choices=["A", "B"], required=True)
    ap.add_argument("--alphas", default="1,-1")
    ap.add_argument("--label", default=None)
    args = ap.parse_args()

    base = json.loads(Path(args.base).read_text(encoding="utf-8"))
    verdict = {row["id"]: bool(row["ok"]) for row in base["rows"] if row.get("error") in (None, "")}
    ordered = sorted(verdict)
    fold_a, fold_b = ordered[0::2], ordered[1::2]
    train = fold_a if args.train_fold == "A" else fold_b

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in suite["cases"]}
    label = args.label or f"style-{args.train_fold}"
    # 6 train cases is enough for a mean; more dilutes the instruction signal with topic variance.
    use = train[:6]
    pos = server.probe_activations([case_prompt(by_id[c]) + TIGHT for c in use], label + "-tight")
    neg = server.probe_activations([case_prompt(by_id[c]) + LOOSE for c in use], label + "-loose")
    built = []
    for alpha in [float(v) for v in args.alphas.split(",") if v.strip()]:
        out = server.make_direction(pos["activation_ids"], neg["activation_ids"], alpha=alpha,
                                    hypothesis="disposition toward emitting a tight final answer instead of "
                                               "long reasoning / candidate dumps")
        built.append({"alpha": alpha, "adapter_id": out["adapter_id"], "difference_norm": out["difference_norm"]})
        print(f"  built alpha={alpha:<5} {out['adapter_id']} dnorm={out['difference_norm']}", flush=True)
    path = ROOT / "trials" / "harness" / f"round-{label}.json"
    path.write_text(json.dumps({"label": label, "cases": use, "built": built, "tensor": pos["tensor"]}, indent=1),
                    encoding="utf-8")
    print(f"[round] {path}")


if __name__ == "__main__":
    main()
