"""Reproduce tb-chem-property's verdict by hand: materialise the leg and run its oracle.

Why this exists. Trial af8896c1fce3a27d5834b7dd graded a FRESH leg as pass -- while its transcript
contains no write_file observation at all and its snapshot holds only the shipped
resources/test_molecules.json. So pytest exited 0 against a workspace with no solution_chem_agent.py,
the deliverable the instruction names. Either the test does not need that file, or it collects nothing
and reports success vacuously -- the same shape as lean4's /app paths and feal's empty gen.py outputs.

Materialising and running settles which. The grader is reproduced rather than argued, as with
tools/repro-lean4-grader.py.

Usage:  python tools/repro-chem-grader.py [TRIAL_ID]
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "trials" / "manifests" / "frontier-hard-portable.json"
DEFAULT_TRIAL = "af8896c1fce3a27d5834b7dd"


def oracle_for(case_id: str) -> tuple[str, dict]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cases = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        cases.extend(group.get("cases") or [])
    match = [c for c in cases if c["id"] == case_id]
    if not match:
        raise SystemExit(f"{case_id} not in the manifest")
    case = match[0]
    return case["oracle"]["tests_code"], (case.get("input") or {}).get("files") or {}


def main() -> int:
    trial_id = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TRIAL
    artifact = ROOT / "trials" / trial_id / "tb-chem-property.base.json"
    if not artifact.is_file():
        print(f"FAIL  no artifact at {artifact}")
        return 1

    leg = json.loads(artifact.read_text(encoding="utf-8"))
    tests_code, shipped = oracle_for("tb-chem-property")
    files = leg.get("files") or {}

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        # The shipped fixture first, then whatever the episode left -- the episode's own files win,
        # which is what grading sees.
        for rel, body in list(shipped.items()) + sorted(files.items()):
            target = tmp / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")

        print(f"--- {trial_id} ---")
        names = sorted(str(p.relative_to(tmp)) for p in tmp.rglob("*") if p.is_file())
        print(f"  files materialised: {names}")
        print(f"  solution_chem_agent.py present: {(tmp / 'solution_chem_agent.py').is_file()}")

        test_file = tmp / "test_repro.py"
        test_file.write_text(tests_code, encoding="utf-8")
        sys.path.insert(0, str(ROOT))
        import workspace_driver as wd
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=line", "-rA", str(test_file)],
            cwd=str(tmp), capture_output=True, text=True, timeout=600, env=wd._grader_env(),
        )
        for line in ((proc.stdout or "") + (proc.stderr or "")).splitlines():
            stripped = line.strip()
            if stripped.startswith(("PASSED", "FAILED", "ERROR", "E ")) or " passed" in stripped \
                    or " failed" in stripped or " no tests ran" in stripped:
                print(f"  pytest | {stripped[:200]}")
        print(f"  exit code: {proc.returncode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
