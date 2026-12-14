"""Screen a CAA (solved-trace vs failing-trace) adapter on the hard suite.

Builds the mean-difference direction from stored activation artifacts, then runs the
server's own paired screening (cached base vs candidate at max-thinking budget) and
prints one compact row per case plus the verdict.  Records `applied` per row: if the
provider never confirms the adapter hash, the trial is void and the script says so.
"""
import argparse
import json
import time
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from episode_harness import MCPClient  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alpha", type=float, default=-1.0)
    ap.add_argument("--suite", default="bbeh-hard-mt")
    ap.add_argument("--max-cases", type=int, default=7)
    ap.add_argument("--max-seconds", type=int, default=1400)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--pos", default="8a6e4e6865c560944d06ab31")
    ap.add_argument("--neg", default="628f5c680d00b50e67f54906")
    ap.add_argument("--tag", default="caa")
    args = ap.parse_args()

    client = MCPClient(ROOT / "server.py")
    client.initialize()

    def call(name, payload):
        res = client.call(name, payload)
        return res.get("result", res)

    adapter = args.adapter
    if not adapter:
        d = call("make_direction", {"positive_ids": [args.pos], "negative_ids": [args.neg],
                                    "alpha": args.alpha,
                                    "hypothesis": f"CAA mean(solved trace) - mean(failing trace), alpha={args.alpha}: "
                                                  "carry the model into the solved-reasoning state on unseen problems"})
        print("direction:", json.dumps(d, ensure_ascii=False)[:400], flush=True)
        adapter = d["adapter_id"]

    t = time.time()
    ev = call("quick_eval", {"adapter_id": adapter, "suite": args.suite,
                             "max_cases": args.max_cases, "max_seconds": args.max_seconds})
    ev["_elapsed_s"] = round(time.time() - t, 1)
    ev["_adapter"] = adapter
    ev["_alpha"] = args.alpha

    out = ROOT / f"trials/harness/quickeval-{args.tag}-{adapter[:8]}.json"
    out.write_text(json.dumps(ev, indent=1, ensure_ascii=False), encoding="utf-8")
    for row in ev.get("rows", []):
        print(f"{row['verdict']:12s} {row['case']:22s} base={row['base_passed']} cand={row['candidate_passed']} "
              f"tok {row['base_tokens']}->{row['candidate_tokens']} applied={row['applied']}", flush=True)
    print("summary:", {k: ev.get(k) for k in ("wins", "losses", "ties", "both_failed", "unknown", "verdict",
                                              "stop_reason", "elapsed_s", "_elapsed_s", "adapter", "_adapter")},
          flush=True)
    print("saved", out, flush=True)


if __name__ == "__main__":
    main()
