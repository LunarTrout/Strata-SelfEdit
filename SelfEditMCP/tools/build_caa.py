"""Build a CAA adapter for one BBEH family from measured prompts.

The probe mean is the mean pre-edit output of the single editable layer over the *prompt prefill*
(engine-side, STRATA_SELFEDIT_PROBE_MEAN=1).  So the contrast has to be made of real prompts:
  positive = prompts whose class we want to amplify (e.g. the family the model fails)
  negative = matched prompts whose class we want to suppress (e.g. same-family prompts it solves)

Both groups must come from the same tensor/model (make_direction enforces it).  Several alphas can
be built in one call; each becomes an independent candidate that cand_measure.py measures.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402

PROMPT_HEAD = ("Answer the following problem. Show your work, then put only the final answer "
               "on the last line, with no bold or extra words.")


def case_prompt(case: dict) -> str:
    """The exact prompt base_measure.py sends, so the probed prefill is the measured one."""
    return PROMPT_HEAD + "\n\n" + case["input"] + "\n\nFinal answer:"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--pos", nargs="+", required=True, help="case ids to amplify (or family names)")
    ap.add_argument("--neg", nargs="+", required=True, help="case ids to suppress (or family names)")
    ap.add_argument("--label", required=True)
    ap.add_argument("--alphas", default="-0.5,-1,-1.5,-2")
    ap.add_argument("--hypothesis", default=None)
    ap.add_argument("--parent", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in suite["cases"]}
    families = {case["id"].rsplit("-", 1)[0] for case in suite["cases"]}

    def resolve(items):
        chosen = []
        for item in items:
            if item in by_id:
                chosen.append(item)
            elif item in families:
                chosen.extend(sorted(cid for cid in by_id if cid.rsplit("-", 1)[0] == item))
            else:
                raise SystemExit(f"unknown case or family: {item}")
        return chosen

    pos_ids, neg_ids = resolve(args.pos), resolve(args.neg)
    missing = [cid for cid in pos_ids + neg_ids if cid not in by_id]
    if missing:
        raise SystemExit(f"missing cases: {missing}")

    pos = server.probe_activations([case_prompt(by_id[cid]) for cid in pos_ids], args.label + "-pos")
    neg = server.probe_activations([case_prompt(by_id[cid]) for cid in neg_ids], args.label + "-neg")
    alphas = [float(value) for value in args.alphas.split(",") if value.strip()]
    built = []
    for alpha in alphas:
        out = server.make_direction(pos["activation_ids"], neg["activation_ids"], alpha=alpha,
                                    hypothesis=args.hypothesis, tensor=pos["tensor"])
        built.append({"alpha": alpha, "adapter_id": out["adapter_id"], "difference_norm": out["difference_norm"]})
    report = {"label": args.label, "suite": args.suite, "pos": pos_ids, "neg": neg_ids,
              "tensor": pos["tensor"], "layer": pos["layer"], "probe_norm": pos["mean_norm"],
              "neg_probe_norm": neg["mean_norm"], "built": built}
    out_path = Path(args.out) if args.out else ROOT / "trials" / "harness" / f"build-{args.label}.json"
    out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"[built] {out_path}")
    for row in built:
        print(f"  alpha={row['alpha']:<6} adapter={row['adapter_id']} dnorm={row['difference_norm']}")


if __name__ == "__main__":
    main()
