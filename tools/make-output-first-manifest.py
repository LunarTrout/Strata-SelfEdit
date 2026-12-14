"""Emit an intervention variant: the same instruction with its deliverable named FIRST.

Why this exists. Three frontier cases stopped before committing their artifact while iterating machinery:
tb-dna-assembly rewrote inspect.py five times and never wrote primers.fasta; tb-relu-extraction grew
steal.py from 3696 to 4712 characters and never wrote stolen_A1.npy; tb-lean4-proof authored a
15-character LeanProj.lean plus scaffolding and left three theorem files untouched. Framing was checked by
reading task.yaml -- all of them name the output in the instruction, so explicitness alone separates
nothing -- and step budget was refuted the same way (dna-assembly ran 16 steps like huarong-dao, which
committed). What has NOT been tested is ORDER: does naming the artifact first make it appear?

The intervention is deliberately minimal. Each case keeps its official instruction verbatim and gains one
prepended sentence naming the file. Nothing else changes: same oracle, same fixtures, same grader, same
budget. If the artifact appears, sequencing inside the prompt matters; if not, the behaviour belongs to
the model rather than to how the task was phrased.

Recorded as an intervention rather than a new task, per EVALUATION.md's rule against invented cases: the
text is the official one, reordered, with one sentence added so the reader can undo it by reading this file.

Usage:  python tools/make-output-first-manifest.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "trials" / "manifests" / "frontier-hard-portable.json"

# --format asks for the stronger intervention: name the file AND its structure. The weaker one is still
# the default so that the two can be compared against each other rather than replaced.
WRITE_FORMAT = "--format" in sys.argv
OUT = (ROOT / "trials" / "manifests" /
       ("output-format-intervention.json" if WRITE_FORMAT else "output-first-intervention.json"))

# case_id -> the deliverable its oracle asserts on. These names come from tests_code, not from taste.
DELIVERABLES = {
    "tb-dna-assembly": "primers.fasta",
    "tb-relu-extraction": "stolen_A1.npy",
}

# What each artifact looks like. Read from the oracle: test_primers asserts only that primers.fasta
# EXISTS, so format is not graded -- which is exactly why stating it is worth a trial. If naming the file
# failed to produce it while naming its structure succeeds, the stopping point was knowing WHAT to write
# rather than wanting to commit.
FORMATS = {
    "primers.fasta": "standard FASTA: one line starting with '>' for each primer, its sequence on the "
                      "following lines",
    "stolen_A1.npy": "a NumPy array saved with np.save, holding the A1 activations for one input row",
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
        entry = json.loads(json.dumps(case))          # deep copy; the original manifest is untouched
        body = (entry.get("input") or {}).get("task") or ""
        shape = FORMATS.get(name)
        if WRITE_FORMAT and shape:
            lead = (f"Write your answer to `{name}` -- {shape}. Then work through everything below.\n\n")
        else:
            lead = f"Write your answer to `{name}`. Then work through everything below.\n\n"
        if body.startswith(lead):
            raise SystemExit(f"{case['id']} already carries the intervention -- rerunning would double it")
        entry["input"]["task"] = lead + body
        entry["fresh_replay"] = True                  # CASE level, where trials_runner reads it
        picked.append(entry)

    if not picked:
        raise SystemExit("no matching cases in the source manifest")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "name": "output-first-intervention",
        "promotion": "diagnostic",
        "note": ("Intervention variant of frontier-hard-portable: each instruction keeps its official text "
                 "and gains one prepended sentence naming the deliverable. Tests whether ORDER inside the "
                 "prompt changes whether the artifact gets committed."),
        "source": str(SOURCE.relative_to(ROOT)),
        "reasoning_effort": data.get("reasoning_effort", "max"),
        "budget": data.get("budget") or {"max_total_tokens": 420000},
        "groups": [{"id": "output_first",
                    "defaults": (data.get("groups") or [{}])[0].get("defaults") or {},
                    "cases": picked}],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {OUT}")
    for entry in picked:
        task = entry["input"]["task"]
        print(f"  {entry['id']:<20} +{len(task) - len(next(c['input']['task'] for c in cases if c['id'] == entry['id']))} chars"
              f"  leads with: {task.splitlines()[0][:74]}")


if __name__ == "__main__":
    main()
