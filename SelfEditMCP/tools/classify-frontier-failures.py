"""Classify frontier legs by why they failed: nothing written, artifact present but wrong, or cut by budget.

Why this exists. Failures have been described case by case; grouping them shows which lever has material left.

A leg counts as 'no writes' when its snapshot holds only the fixtures it was given, 'artifact' when a file beyond
the fixtures appears, and 'cut' when the summary reports a wall or an exhausted packet budget.

Usage:  python tools/classify-frontier-failures.py CASE [CASE ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def definitions_of(case_id: str) -> tuple[set[str], str | None]:
    """Fixtures and declared deliverable for a case, taken from whichever manifest names it.

    Reading both together lets the classifier say whether the artifact the task asks for appeared, which is the
    distinction the previous version could not make: probe scripts and missing deliverables looked alike.
    """
    for path in sorted((ROOT / "trials" / "manifests").glob("*.json")):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for group in manifest.get("groups") or []:
            for case in group.get("cases") or []:
                if case.get("id") == case_id:
                    payload = case.get("input") or {}
                    return set(payload.get("files") or {}), payload.get("deliverable")
    return set(), None


def main() -> int:
    wanted = sys.argv[1:]
    counts: dict[str, dict[str, int]] = {}
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        summary = result.get("summary") or {}
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            case_id = entry.get("case")
            if wanted and case_id not in wanted:
                continue
            leg = entry.get("base")
            if not leg or leg.get("cached"):
                continue
            # result.json does not carry file snapshots; the leg artifact does. Reading only the summary field
            # labelled every leg 'no_writes', which is what the first run showed.
            artifact = result_path.parent / f"{case_id}.base.json"
            snapshot: dict = {}
            if artifact.is_file():
                try:
                    snapshot = json.loads(artifact.read_text(encoding="utf-8")).get("files") or {}
                except (OSError, ValueError):
                    snapshot = {}
            fixtures, deliverable = definitions_of(case_id)
            written = set(snapshot.keys()) - fixtures
            verdict = entry.get("verdict") or "ungraded"
            cut = bool(summary.get("stop_reason")) or bool(leg.get("budget_wall"))
            if cut:
                kind = "cut"
            elif deliverable and deliverable in written:
                kind = "deliverable_written"
            elif written:
                kind = "scripts_only"
            else:
                kind = "nothing_written"
            bucket = counts.setdefault(case_id, {})
            bucket[f"{verdict}/{kind}"] = bucket.get(f"{verdict}/{kind}", 0) + 1

    for case_id in sorted(counts):
        print(f"{case_id:<24} {counts[case_id]}")
    if not counts:
        print("no matching legs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
