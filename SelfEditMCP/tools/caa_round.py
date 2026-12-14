"""One self-edit round with a real train/held-out split on the 23-case BBEH suite.

Each BBEH family has exactly one case, so a per-family contrast cannot exist and building the
direction from the cases it is graded on would be in-sample.  Protocol:

  fold A = even positions of the sorted case ids, fold B = odd ones (deterministic, balanced)
  direction u = normalize(mean(prefill of cases the base model SOLVED in the train fold)
                        - mean(prefill of cases the base model FAILED in the train fold))
  candidate   = that adapter, measured on ALL cases

The train fold is in-sample by construction; the held-out fold is the only honest evidence.
Run it twice (--train-fold A and B) so each fold is held out once.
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


def folds(ids):
    ordered = sorted(ids)
    return ordered[0::2], ordered[1::2]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="base_measure.py result (effort xhigh)")
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--train-fold", choices=["A", "B"], required=True)
    ap.add_argument("--alphas", default="-0.5,-1,-1.5")
    ap.add_argument("--label", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    base = json.loads(Path(args.base).read_text(encoding="utf-8"))
    verdict = {row["id"]: bool(row["ok"]) for row in base["rows"] if row.get("error") in (None, "")}
    if not verdict:
        raise SystemExit("base result has no graded rows")
    fold_a, fold_b = folds(verdict)
    train, held = (fold_a, fold_b) if args.train_fold == "A" else (fold_b, fold_a)
    solved = [cid for cid in train if verdict.get(cid)]
    failed = [cid for cid in train if cid in verdict and not verdict[cid]]
    print(f"base pass {sum(verdict.values())}/{len(verdict)}  train={len(train)} (solved {len(solved)}, failed {len(failed)})  held-out={len(held)}")
    if len(solved) < 2 or len(failed) < 2:
        raise SystemExit(f"train fold needs >=2 solved and >=2 failed cases, got {len(solved)}/{len(failed)}")

    suite = json.loads((server.BENCH_ROOT / f"{args.suite}.json").read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in suite["cases"]}
    label = args.label or f"caa-{args.suite}-{args.train_fold}"
    pos = server.probe_activations([case_prompt(by_id[cid]) for cid in solved], label + "-solved")
    neg = server.probe_activations([case_prompt(by_id[cid]) for cid in failed], label + "-failed")
    built = []
    for alpha in [float(value) for value in args.alphas.split(",") if value.strip()]:
        out = server.make_direction(pos["activation_ids"], neg["activation_ids"], alpha=alpha,
                                    hypothesis=(f"{args.suite} max-thinking: amplify the prefill state of solved cases "
                                                f"({len(solved)}) over failed ones ({len(failed)}); train fold {args.train_fold}"))
        built.append({"alpha": alpha, "adapter_id": out["adapter_id"], "difference_norm": out["difference_norm"]})
        print(f"  built alpha={alpha:<5} {out['adapter_id']} dnorm={out['difference_norm']}")
    report = {"label": label, "suite": args.suite, "train_fold": args.train_fold, "train": train,
              "held_out": held, "solved": solved, "failed": failed, "tensor": pos["tensor"], "built": built}
    path = Path(args.out) if args.out else ROOT / "trials" / "harness" / f"round-{label}.json"
    path.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"[round] {path}")


if __name__ == "__main__":
    main()
