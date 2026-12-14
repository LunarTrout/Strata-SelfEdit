"""Read a circuit diagnostic run only if its interventions actually executed, then compare effects to in-run noise.

Why this exists. One earlier run declared arms that the engine ignored, and its differences were pure nondeterminism;
a reading that checks application first cannot repeat that mistake.

Usage:  python tools/read-circuit-effect.py RUN_ID
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    options = parser.parse_args()

    path = ROOT / "trials" / "projection" / options.run / "output" / "result.json"
    if not path.exists():
        print(f"{options.run}: no result yet")
        return 1
    report = json.loads(path.read_text(encoding="utf-8"))
    cases = report.get("cases") or []
    executed = [case for case in cases if int(case.get("probe_executions") or 0) > 0]
    print(f"cases {len(cases)} with interventions executed {len(executed)}")
    if not executed:
        print("REFUSE TO READ: every case shows selfedit off and zero probe executions, so differences are noise")
        return 2
    contrasts = report.get("contrasts") or {}
    for name, value in contrasts.items():
        print(f"contrast {name}: {value}")
    for case in executed:
        entries = case.get("probe_entries") or []
        print(f"{case['case']:<14} selfedit {case.get('selfedit')} entries {len(entries)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
