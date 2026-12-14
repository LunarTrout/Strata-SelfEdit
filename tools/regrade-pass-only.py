"""Re-grade every archived leg of a pass-only cell and report which passes survive the fixed grader.

Why this exists. 31 of 114 passing cells rest on `pass` verdicts recorded before `_grader_argv`, i.e. before
workspace_tests called pytest-style oracles with an interpreter that invoked no tests at all. Trial
c765ac15 re-graded five legs in 2.023 s; this does the same for the whole exposed set, from artifacts
rather than by spending another episode.

How it works. A trial directory holds result.json plus one JSON per leg, and the leg JSON carries the
files the episode produced. grade_workspace already re-materialises that snapshot when no live workspace is
recorded, so grading is a pure function of archived text -- no model call, no lease, no tokens. The case
definitions (oracle.tests_code, input.environment) are indexed from every manifest under trials/manifests.

Reported per leg: the verdict stored at trial time against the verdict produced now. Agreements confirm the
old record; disagreements are the passes that did not survive.

Usage:  python tools/regrade-pass-only.py [--limit N]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workspace_driver import grade_workspace  # noqa: E402


def index_cases():
    """Map case id -> case definition, taken from whatever manifest declares it."""
    cases = {}
    for path in sorted((ROOT / "trials" / "manifests").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        groups = list(data.get("groups") or [])
        entries = list(data.get("cases") or [])
        for group in groups:
            entries.extend(group.get("cases") or [])
        for entry in entries:
            if isinstance(entry, dict) and entry.get("id"):
                cases.setdefault(str(entry["id"]), entry)   # first declaration wins; deterministic by path
    return cases


def recorded_verdicts(trial_dir: Path):
    """{(case, phase): verdict} from a trial's result.json.

    Leg artifacts carry no per-leg verdict -- the first run of this tool compared against '?' and printed
    every row as a disagreement, which was fiction rather than finding. The verdicts live in result.json's
    cases array, so that is where they are read from now.
    """
    path = trial_dir / "result.json"
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    for entry in data.get("cases") or []:
        if isinstance(entry, dict) and entry.get("case"):
            out[(str(entry["case"]), str(entry.get("phase")))] = str(entry.get("verdict") or "?")
    return out


PHASE_FOR_SUFFIX = {"base": "base-graded", "candidate": "candidate"}


def main() -> int:
    limit = 0
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    # --exclude: the whole-set run timed out at 400 s because lean4 legs materialise snapshots carrying a
    # full .lake checkout. Naming such families lets the rest be measured in bounded batches instead of
    # losing the entire result to one heavy case.
    exclude = (sys.argv[sys.argv.index("--exclude") + 1].split(",") if "--exclude" in sys.argv else [])
    excluded_cases = 0

    inventory = json.loads((ROOT / "trials" / "passes-inventory.json").read_text(encoding="utf-8"))
    cases = index_cases()
    checked = skipped_no_case = 0
    survived = broken = missing_oracle = 0
    rows = []

    for case_id, cells in sorted(inventory.items()):
        if any(token and token in case_id for token in exclude):
            excluded_cases += 1
            continue
        entry = cases.get(case_id)
        for cell in cells:
            label, passed, _total, mix = (list(cell) + ["?", 0, 0, {}])[:4]
            if not passed or any(v in ("win", "tie") for v in (mix or {})):
                continue                                  # corroborated already; not exposed
            if limit and checked >= limit:
                break
            legs = sorted((ROOT / "trials").glob(f"*/{case_id}.*.json"))
            for leg_path in legs:
                artifact = json.loads(leg_path.read_text(encoding="utf-8"))
                suffix = leg_path.name[len(case_id) + 1:-len(".json")]
                recorded = recorded_verdicts(leg_path.parent)
                stored = recorded.get((case_id, PHASE_FOR_SUFFIX.get(suffix, suffix)), "-")
                if entry is None or not (entry.get("oracle") or {}).get("tests_code"):
                    missing_oracle += 1
                    continue
                ok, detail = grade_workspace(entry, artifact)
                text = str(detail or "")
                # A grader that raised is not a failing test. Calling both 'fail' would have counted the
                # toolchain's absence as the model's failure, which is exactly the conflation this file is
                # meant to avoid.
                now = "pass" if ok else ("error" if "Traceback" in text else "fail")
                checked += 1
                if now == "pass":
                    survived += 1
                elif now == "fail":
                    broken += 1
                rows.append((case_id, label, leg_path.parent.name[:8], stored, now,
                             "" if ok else str(detail).strip().splitlines()[0][:90] if detail else ""))

    print(f"cases skipped by --exclude: {excluded_cases}")
    print(f"legs re-graded : {checked}   (no usable oracle in any manifest: {missing_oracle})")
    print(f"  pass survives : {survived}")
    print(f"  pass broke    : {broken}")
    print(f"  grader errored: {sum(1 for row in rows if row[4] == 'error')}")
    print()
    # Names of the survivors matter more than their count: the next step measures them as FRESH runs, and
    # a number without case ids cannot be acted on.
    print("survivors -- archived legs that still pass under the fixed grader:")
    survivor_cases: Counter = Counter()
    for case_id, label, trial, stored, now, note in sorted(rows):
        if now == "pass":
            survivor_cases[case_id] += 1
            print(f"  {case_id:<30} {label:<26} {trial}")
    print()
    print("survivors per case:", dict(survivor_cases.most_common()))
    print()
    print("disagreements -- a recorded pass that the fixed grader fails (stored '-' = no record to compare):")
    shown = 0
    for case_id, label, trial, stored, now, note in rows:
        if stored in ("-", now) or shown >= 25:
            continue
        shown += 1
        print(f"  {case_id:<30} {label:<26} {trial}  {stored}->{now}  {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
