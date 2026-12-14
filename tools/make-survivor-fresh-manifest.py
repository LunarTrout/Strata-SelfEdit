"""Assemble the three surviving cases into one fresh packet, copied verbatim from existing manifests.

Why these three. Re-grading every archived leg of the exposed pass-only cells left 46 passing legs spread over
exactly three case ids: regression-2048-move-ws, tb-huarong-dao and tb-regex-log. Those are also the three
legs that inventory-deliverables found WRITING their oracle's named artifact, so agreement between two
independent readings is worth spending episodes on.

Fresh legs matter here more than anywhere: survival under re-grading says the archived artifact satisfied the
corrected grader, not that the case passes today. Each case definition is taken as-is from whichever manifest
declares it -- prompt/oracle text untouched -- and fresh_replay is set at CASE level, where trials_runner reads
it (L1055), after an earlier generator put it inside input and was silently ignored.

Usage:  python tools/make-survivor-fresh-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# regression-2048-move-ws is excluded: trial d9e8909e already measured it fresh and it PASSED at 37 915
# completion (25 655 reasoning) in 353 s. The packet then stopped on 'token budget exhausted: 172053/120000',
# so one episode cost more than the whole budget -- the remaining two are run with room for both.
WANTED = ("tb-huarong-dao", "tb-regex-log")


def index_cases():
    cases = {}
    for path in sorted((ROOT / "trials" / "manifests").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        entries = list(data.get("cases") or [])
        for group in data.get("groups") or []:
            entries.extend(group.get("cases") or [])
        for entry in entries:
            if isinstance(entry, dict) and entry.get("id") and entry["id"] not in cases:
                cases[entry["id"]] = (entry, path.name)
    return cases


def main() -> None:
    index = index_cases()
    picked, missing = [], []
    for case_id in WANTED:
        found = index.get(case_id)
        if not found:
            missing.append(case_id)
            continue
        entry, source = found
        case = json.loads(json.dumps(entry))          # deep copy; source manifests stay untouched
        case["fresh_replay"] = True                   # CASE level, not inside input
        picked.append((case, source))

    if missing:
        raise SystemExit(f"no manifest declares: {missing}")

    graders = sorted({(entry.get("graders") or ["contains"])[0]["id"]
                      for entry, _ in [(case, src) for case, src in picked]} | {"contains"})
    out = ROOT / "trials" / "manifests" / "survivors-fresh-rest.json"
    out.write_text(json.dumps({
        "name": "survivors-fresh",
        "promotion": "diagnostic",
        "note": ("The three cases whose archived legs survived re-grading under the fixed grader, re-run with "
                 "fresh legs. Definitions copied verbatim; no text invented."),
        "source": ", ".join(sorted({src for _, src in picked})),
        "reasoning_effort": "max",
        # Raised from 120 000 because one case alone consumed 172 053; ceilings here are 24 000 and 48 000.
        "budget": {"max_total_tokens": 200000},
        "groups": [{"id": "survivors",
                    "defaults": {"driver": {"id": "workspace", "version": "1"},
                                 "graders": [{"id": "workspace_tests"}]},
                    "cases": [case for case, _ in picked]},],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {out}")
    for case, source in picked:
        keys = sorted((case.get("input") or {}).keys())
        print(f"  {case['id']:<26} fresh_replay={case.get('fresh_replay')} from {source} input_keys={keys}")


if __name__ == "__main__":
    main()
