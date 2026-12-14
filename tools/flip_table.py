"""Paired flip table: candidate arms vs the base cache on the same cases and effort.

Reads every `cand-<suite>-*.json` plus a base result file and prints, per arm, the four flip
counts that matter (gained, lost, kept pass, kept fail) with the per-case detail.  A net gain is
`gained - lost`, and it is only meaningful on held-out cases -- pass `--held` to restrict.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "trials" / "harness"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--glob", default="cand-bbeh23-*.json")
    ap.add_argument("--held", default=None, help="round json whose held_out list restricts the table")
    args = ap.parse_args()

    base = {r["id"]: r for r in json.loads(Path(args.base).read_text(encoding="utf-8"))["rows"]}
    held = None
    if args.held:
        held = set(json.loads(Path(args.held).read_text(encoding="utf-8"))["held_out"])

    for path in sorted(HARNESS.glob(args.glob)):
        doc = json.loads(path.read_text(encoding="utf-8"))
        rows = [r for r in doc.get("rows", []) if r.get("error") in (None, "") and r["id"] in base]
        if held is not None:
            rows = [r for r in rows if r["id"] in held]
        if not rows:
            continue
        gained, lost, kept, still = [], [], [], []
        for r in rows:
            before, after = bool(base[r["id"]]["ok"]), bool(r["ok"])
            (gained if after and not before else lost if before and not after
             else kept if after else still).append(r)
        print(f"\n== {path.name}  cases={len(rows)}  base_pass={sum(bool(base[r['id']]['ok']) for r in rows)}"
              f"  cand_pass={sum(bool(r['ok']) for r in rows)}  net={len(gained) - len(lost):+d}")
        for name, group in (("GAIN", gained), ("LOSS", lost)):
            for r in group:
                print(f"   {name} {r['id']:<26} tok={r.get('tokens')} got={str(r.get('got'))[:28]!r}"
                      f" want={str(r.get('target'))[:20]!r}")
        if still:
            print(f"   still failing: {', '.join(r['id'] for r in still)}")


if __name__ == "__main__":
    main()
