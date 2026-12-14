"""Fast, restart-free iteration: pack a localized composition and queue one clean fork.

Design decisions are measured in trials/logic-fork/traj320_*.md, not guessed:
  * wall must let ONE file write plus a submission step fit  -> max_steps >= 3
    (max_steps 2 produced structural both_failed: no submission step existed)
  * wall 3000 is truncation-dominated (reasoning alone ate the budget, base and candidate
    reported identical reasoning tokens on step 1) -> use 4000
  * grader must accept any harness filename except move.py (a strict 'check.py' rule
    mis-graded a passing leg), and independence is measured offline, never asserted
  * tokens_spent/stop_reason are NOT a measure of leg completion (sum of leg completion
    tokens was 19724 while tokens_spent reported 45567), so budget is planned from wall*legs

Usage:
  python -X utf8 tools/iter_verify_fork.py --dry            # print the plan, no GPU
  python -X utf8 tools/iter_verify_fork.py                  # pack + queue fork
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN_BUDGET = 40000
TESTS_CODE = """import pathlib,subprocess,sys
h=[p for p in pathlib.Path('.').glob('*.py') if p.name!='move.py']
assert h, 'no verification harness produced'
bad=[]
for p in h:
    r=subprocess.run([sys.executable,p.name],capture_output=True,text=True)
    if r.returncode!=0: bad.append(p.name+': '+(r.stdout+r.stderr).strip()[-200:])
assert not bad, 'harness fails against workspace code -> '+' | '.join(bad)
"""


def load_proposal(rel: str) -> dict:
    p = ROOT / rel
    d = json.loads(p.read_text(encoding="utf-8-sig"))
    if not d.get("tensor") or not d.get("lefts") or not d.get("rights"):
        raise SystemExit(f"{rel}: proposal needs tensor/lefts/rights (got keys {sorted(d)})")
    return d


def plan(wall: int, steps: int) -> dict:
    legs = 6  # 3 branches x (base + candidate); control leg is base-only in practice
    need = wall * steps
    return {"wall": wall, "max_steps": steps, "planned_tokens": need,
            "token_budget": TOKEN_BUDGET, "fits": need <= 0.9 * TOKEN_BUDGET,
            "submission_step_possible": steps >= 3}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", default="trials/evolution/l19-compile-rank1.proposal.json")
    ap.add_argument("--right", default="trials/evolution/gdn-ms-contrast.proposal.json")
    ap.add_argument("--wall", type=int, default=4000)
    ap.add_argument("--steps", type=int, default=3)
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    p = plan(args.wall, args.steps)
    print(json.dumps(p, indent=1))
    if not p["fits"]:
        raise SystemExit("planned tokens exceed budget: lower wall or steps")
    if not p["submission_step_possible"]:
        raise SystemExit("max_steps < 3 leaves no submission step (structural both_failed)")

    left, right = load_proposal(args.left), load_proposal(args.right)
    print(f"components: {left['tensor']} + {right['tensor']}")
    if args.dry:
        return

    print("(pack + fork are issued through the SelfEdit MCP tools; this script validates the plan only)")
    print(json.dumps({"left_tensor": left["tensor"], "right_tensor": right["tensor"],
                      "grader": "workspace_tests", "tests_code_len": len(TESTS_CODE)}))


if __name__ == "__main__":
    main()
