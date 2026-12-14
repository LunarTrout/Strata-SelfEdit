"""Which archived legs give an unhedged baseline for a case, before and after the checkpoint swap?

Why this exists. Trial cc2c8cc0 measured tb-dna-assembly on the new IQ3_XXS trunk at 5 882 completion
tokens (4 935 reasoning), fail. Every earlier dna-assembly number came from an INTERVENTION -- HINT, the
first-write cut, or phase B twice -- so quoting them against it would compare different prompts. The claim
being tested is 'less overthinking at equal result', which needs one plain run per side.

What counts as unhedged: a leg whose trial's manifest contains no input.deliverable, no emit_after_write
and no stop_after_first_write for that case. Those three keys are exactly what the interventions added, so
their absence is checkable from artifacts rather than remembered.

Usage:  python tools/compare-across-swap.py [case_id]
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEDGES = ("deliverable", "emit_after_write", "stop_after_first_write")


def artifact_hedges(trial_dir: Path, case: str, side: str):
    """Detect intervention traces from the leg's own artifact, not from a manifest.

    The previous version asked trials/<id>.json for cases and got nothing, so every row was labelled plain --
    including ef8038fa (HINT delivered five times) and 6a43761c (episode cut on first write). The traces are
    in the artifact itself: '[HINT]' appears in observations, phase_b_asked marks the event that asked,
    and the cut leaves its sentence in `final`. Prompt-lead interventions leave no trace here, so those stay
    marked unknown rather than being silently called plain.
    """
    path = trial_dir / f"{case}.{side}.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    events = [e for e in (data.get("events") or []) if isinstance(e, dict)]
    found = []
    if any("[HINT]" in str(e.get("observation") or "") for e in events):
        found.append("hint")
    if any(bool(e.get("phase_b_asked")) for e in events):
        found.append("phaseB")
    if "stop_after_first_write" in str(data.get("final") or ""):
        found.append("cut")
    return "+".join(found) if found else "plain"


def manifest_flags(manifest_path: Path) -> dict:
    """case_id -> tuple of hedge flags present in that manifest."""
    out = {}
    if not manifest_path.is_file():
        return out
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    entries = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        entries.extend(group.get("cases") or [])
    for entry in entries:
        if isinstance(entry, dict) and entry.get("id"):
            inp = entry.get("input") or {}
            out[str(entry["id"])] = tuple(key for key in HEDGES if key in inp)
    return out


def main() -> int:
    wanted = None
    args = [a for a in __import__("sys").argv[1:] if not a.startswith("-")]
    if args:
        wanted = args[0]

    rows = []
    for trial_dir in sorted(ROOT.glob("trials/*/")):
        submission = trial_dir.parent / f"{trial_dir.name}.json"
        flags = manifest_flags(submission) if submission.is_file() else {}
        result_path = trial_dir / "result.json"
        if not result_path.is_file():
            continue
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "")[:8]
        # result.json does NOT carry a `cases` key -- the first run of this tool returned zero rows on
        # 186 directories because of that assumption. Baseline runs store `baseline`, paired runs `pairs`,
        # and usage sits INSIDE each leg (base / candidate), not beside it.
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            case = str(entry.get("case") or "")
            if wanted and case != wanted:
                continue
            for side in ("base", "candidate"):
                leg = entry.get(side)
                usage = (leg or {}).get("usage") or {}
                if not usage:
                    continue
                from_artifact = artifact_hedges(trial_dir, case, side)
                # Prefer the artifact's own traces; fall back to manifest keys only when no artifact exists.
                hedges = from_artifact if from_artifact else ("+".join(flags.get(case) or ()) or "unknown")
                rows.append((runtime, trial_dir.name[:8], case, f"{side}:{entry.get('verdict')}",
                             int(usage.get("completion_tokens") or 0),
                             int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0),
                             hedges or "unknown"))

    print(f"{'runtime':<9} {'trial':<9} {'case':<20} {'verdict':<10} {'compl':>7} {'reason':>7}  prompt-hedges")
    print("-" * 84)
    for row in sorted(rows, key=lambda r: (r[2], r[0])):
        mark = "" if row[6] == "plain" else f"  [hedged]"
        print(f"{row[0]:<9} {row[1]:<9} {row[2]:<20} {row[3]:<10} {row[4]:>7} {row[5]:>7}  {row[6]}{mark}")
    plain = [r for r in rows if r[6] == "plain"]
    print()
    print(f"rows: {len(rows)}   unhedged: {len(plain)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
