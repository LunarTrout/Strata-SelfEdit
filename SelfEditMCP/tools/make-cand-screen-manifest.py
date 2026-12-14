"""Build the screening package that a fitted candidate will be judged on: two identical forks plus a regression.

Why this exists. The contract allows at most two informative packages per mechanism, and each needs repeated forks and a
separate regression case; deriving it from an existing compliant manifest keeps graders and provenance intact.

Usage:  python tools/make-cand-screen-manifest.py --source arc-instability-probe.json --cases arc-05269061 --out cand-arc-screen.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--cases", required=True, help="comma separated case ids present in the source manifest")
    parser.add_argument("--out", required=True)
    options = parser.parse_args()

    source = json.loads((ROOT / "trials" / "manifests" / options.source).read_text(encoding="utf-8"))
    wanted = [name.strip() for name in options.cases.split(",") if name.strip()]
    by_base: dict[str, dict] = {}
    for group in source["groups"]:
        for case in group["cases"]:
            base = case["id"].rsplit("-r", 1)[0].rsplit("-control", 1)[0]
            by_base.setdefault(base, case)

    cases: list[dict] = []
    for name in wanted:
        if name not in by_base:
            raise SystemExit(f"case {name} absent from {options.source}; available {sorted(by_base)}")
        original = dict(by_base[name])
        original.pop("driver", None)
        repeat = dict(original)
        repeat["id"] = f"{name}-r0"
        repeat["regression"] = False
        twin = dict(original)
        twin["id"] = f"{name}-r1"
        twin["regression"] = False
        guard = dict(original)
        guard["id"] = f"{name}-reg"
        guard["regression"] = True
        cases.extend([repeat, twin, guard])

    package = {
        "name": options.out.replace(".json", ""),
        "promotion": "diagnostic",
        "reasoning_effort": source.get("reasoning_effort", "max"),
        "budget": source.get("budget"),
        "groups": [{"id": options.out.replace(".json", ""), "defaults": {"driver": {"id": "pi_workspace", "version": "1"}},
                    "cases": cases}],
    }
    path = ROOT / "trials" / "manifests" / options.out
    path.write_text(json.dumps(package, ensure_ascii=False, indent=1), encoding="utf-8")
    graders = {tuple(sorted(g.get("id", "?") for g in case.get("graders") or [])) for case in cases}
    print(f"wrote {path.name} cases {len(cases)} graders {graders}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
