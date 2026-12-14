"""Print every passing leg of one case with its grader detail, ceiling and snapshot contents.

Why this exists. dna-assembly shows passes classified as scripts_only, so either its manifests omit a deliverable
field or the passes came from checks that label cannot see; the grader details settle which.

Usage:  python tools/show-passing-legs.py CASE
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    wanted = sys.argv[1] if len(sys.argv) > 1 else "tb-dna-assembly"
    shown = 0
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        summary = result.get("summary") or {}
        plan = {item.get("case"): item for item in (summary.get("validation") or {}).get("plan") or []}
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            if entry.get("case") != wanted:
                continue
            verdict = entry.get("verdict")
            if verdict not in ("pass", "win", "tie"):
                continue
            for leg_name in ("base", "candidate"):
                leg = entry.get(leg_name)
                if not leg or leg.get("cached"):
                    continue
                artifact = result_path.parent / f"{wanted}.{leg_name}.json"
                snapshot = {}
                if artifact.is_file():
                    try:
                        snapshot = json.loads(artifact.read_text(encoding="utf-8")).get("files") or {}
                    except (OSError, ValueError):
                        snapshot = {}
                ceiling = (plan.get(wanted) or {}).get("max_tokens")
                # Baseline entries carry 'graders', pairs carry 'base_graders'/'candidate_graders'; looking only
                # for the pair keys printed nothing for baseline legs.
                graders = (entry.get(f"{leg_name}_graders") or entry.get("graders") or [])
                print(f"{result_path.parent.name[:8]} {leg_name:<9} verdict={verdict:<5} ceiling={ceiling} "
                      f"completion={(leg.get('usage') or {}).get('completion_tokens')}")
                for grader in graders:
                    print(f"    grader {grader.get('id')}: passed={grader.get('passed')} detail={str(grader.get('detail'))[:80]}")
                print(f"    snapshot: {sorted(snapshot.keys())}")
                shown += 1
    print(f"\nlegs shown: {shown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
