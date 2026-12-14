"""Statistical promotion gate for a candidate adapter measured on the same suite as the base.

Both legs must come from the same suite, the same reasoning effort and the same engine, so the
only difference between them is the adapter.  The gate is deliberately conservative because the
adapter is later promoted to the editor of every future trial:

  wins   = base fails, candidate passes
  losses = base passes, candidate fails
  ties   = both pass / both fail

Promotion needs  wins >= 2,  wins > losses,  exact one-sided sign test p <= alpha  and
losses <= max(1, wins // 3).  The last rule exists because this system already had a leader
revoked for regressing Max Thinking: an adapter that trades solved cases for new ones is not an
improvement, no matter how the totals look.

Usage:
  python tools/promote.py --base trials/harness/base-bbeh23-xhigh.json \
                          --cand trials/harness/cand-bbeh23-9a0fbe97.json --alpha 0.05
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sign_test_p(wins: int, losses: int) -> float:
    """Exact one-sided P(X >= wins) for X ~ Binomial(wins + losses, 1/2)."""
    n = wins + losses
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(wins, n + 1)) / (2 ** n)


def load_rows(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {r["id"]: r for r in data.get("rows", [])}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    base = load_rows(Path(args.base))
    cand = load_rows(Path(args.cand))
    shared = sorted(set(base) & set(cand))
    wins, losses, ties_pass, ties_fail, skipped, void = [], [], [], [], [], []
    tok_base = tok_cand = 0.0
    for cid in shared:
        b, c = base[cid], cand[cid]
        if b.get("error") or c.get("error"):
            skipped.append(cid)
            continue
        if c.get("applied") is False and c.get("base_ok") is not False:
            # engine never confirmed the adapter hash: this row cannot prove anything
            void.append(cid)
        tok_base += float(b.get("tokens") or 0)
        tok_cand += float(c.get("tokens") or 0)
        if b["ok"] and c["ok"]:
            ties_pass.append(cid)
        elif b["ok"] and not c["ok"]:
            losses.append(cid)
        elif not b["ok"] and c["ok"]:
            wins.append(cid)
        else:
            ties_fail.append(cid)

    n_wins, n_losses = len(wins), len(losses)
    p = sign_test_p(n_wins, n_losses)
    loss_cap = max(1, n_wins // 3)
    reasons = []
    if n_wins < 2:
        reasons.append(f"wins {n_wins} < 2")
    if n_wins <= n_losses:
        reasons.append(f"wins {n_wins} <= losses {n_losses}")
    if p > args.alpha:
        reasons.append(f"p {p:.4f} > {args.alpha}")
    if n_losses > loss_cap:
        reasons.append(f"losses {n_losses} > cap {loss_cap}")
    if void:
        reasons.append(f"{len(void)} row(s) with unconfirmed adapter")
    promoted = not reasons

    graded = n_wins + n_losses + len(ties_pass) + len(ties_fail)
    print(f"base={args.base}")
    print(f"cand={args.cand}")
    print(f"graded={graded} wins={n_wins} losses={n_losses} keep={len(ties_pass)} both_fail={len(ties_fail)} "
          f"skipped={len(skipped)} void={len(void)}")
    print(f"base_pass={len(ties_pass) + n_losses} cand_pass={len(ties_pass) + n_wins} "
          f"p={p:.4f} alpha={args.alpha} loss_cap={loss_cap}")
    if graded:
        print(f"mean_tokens base={tok_base / graded:.0f} cand={tok_cand / graded:.0f}")
    for cid in wins:
        print(f"  WIN  {cid}")
    for cid in losses:
        print(f"  LOSS {cid}")
    print(("PROMOTE " if promoted else "REJECT  ") + "; ".join(reasons))

    out = Path(args.out) if args.out else (
        ROOT / "trials" / "promotions" / f"{Path(args.cand).stem}-{int(time.time())}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"base": args.base, "cand": args.cand, "alpha": args.alpha,
                               "graded": graded, "wins": wins, "losses": losses,
                               "keep": ties_pass, "both_fail": ties_fail, "void": void,
                               "p": p, "loss_cap": loss_cap, "promoted": promoted,
                               "reasons": reasons, "ts": time.time()},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[out] {out}")
    sys.exit(0 if promoted else 1)


if __name__ == "__main__":
    main()
