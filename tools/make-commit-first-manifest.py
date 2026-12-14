"""Emit the harness-side intervention: cases whose instruction declares a deliverable to write first.

Why this variant exists. Four prompt-side explanations for "builds machinery, never commits" were refuted
by reading task.yaml (every case names its artifact), by step counts (dna-assembly's 16 matched
huarong-dao's, which committed), by trial 880ceaf0 (naming the file first changed nothing) and by trial
1f373130 (stating its format changed nothing). The edit axis fell too: cf6c700e returned both_failed with
rank-1 writing nothing through write_file. What none of those touched is making EMITTING the first act, so
workspace_driver now reads `input.deliverable` and appends "[HINT] <file> has not been written yet." to
every observation until a write_file happens.

This generator supplies that field for two cases. Both keep their official instruction verbatim -- no
reordering, no added sentence -- because the pressure comes from the harness, not from the prompt. That
is what separates it from the two earlier interventions.

Usage:  python tools/make-commit-first-manifest.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "manifests" / "frontier-hard-portable.json"
# --stop-after-write produces the structural variant: episodes that end on their first write_file. Six
# nudges failed to produce an artifact, so this changes WHEN emitting can happen instead of urging it.
STOP_AFTER_WRITE = "--stop-after-write" in sys.argv
PHASE_B = "--phase-b" in sys.argv
NAMES = {True: "phase-b-emit.json", False: None}
OUT = (ROOT / "trials" / "manifests" /
       ("phase-b-emit.json" if PHASE_B else
        "stop-after-first-write.json" if STOP_AFTER_WRITE else
        "commit-first-intervention.json"))

# case_id -> deliverable, taken from each oracle's tests_code rather than chosen by taste.
DELIVERABLES = {
    "tb-dna-assembly": "primers.fasta",
    "tb-relu-extraction": "stolen_A1.npy",
}


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    cases = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        cases.extend(group.get("cases") or [])

    picked = []
    for case in cases:
        name = DELIVERABLES.get(case["id"])
        if not name:
            continue
        entry = json.loads(json.dumps(case))          # deep copy; source manifest stays untouched
        entry["input"]["deliverable"] = name
        entry["fresh_replay"] = True                  # CASE level, where trials_runner reads it
        if STOP_AFTER_WRITE:
            entry["input"]["stop_after_first_write"] = True
        if PHASE_B:
            # Phase B asks for the artifact ONCE, after the first write. Both flags off means the plain
            # single-phase case, so this variant differs from 6a43761c by one question rather than by shape.
            entry["input"]["emit_after_write"] = True
        picked.append(entry)

    if not picked:
        raise SystemExit("no matching cases in the source manifest")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    defaults = next((g.get("defaults") for g in (data.get("groups") or []) if g.get("defaults")), {})
    OUT.write_text(json.dumps({
        "name": "commit-first-intervention",
        "promotion": "diagnostic",
        "note": ("Harness-side intervention: input.deliverable makes every observation remind the model "
                 "that the named file is unwritten until a write_file occurs. Instruction text is untouched."),
        "source": str(SOURCE.relative_to(ROOT)),
        "reasoning_effort": data.get("reasoning_effort", "max"),
        "budget": data.get("budget") or {"max_total_tokens": 420000},
        "groups": [{"id": "commit_first", "defaults": defaults, "cases": picked}],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {OUT}")
    for entry in picked:
        official = next(c["input"]["task"] for c in cases if c["id"] == entry["id"])
        intact = entry["input"]["task"] == official
        print(f"  {entry['id']:<20} deliverable={entry['input']['deliverable']:<16} "
              f"instruction verbatim={intact}  fresh_replay={entry.get('fresh_replay')}"
              f"  stop_after_first_write={entry['input'].get('stop_after_first_write')}"
              f"  emit_after_write={entry['input'].get('emit_after_write')}")


if __name__ == "__main__":
    main()
