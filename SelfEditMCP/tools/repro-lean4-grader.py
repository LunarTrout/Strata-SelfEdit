"""Reproduce the lean4 verdict by hand: materialise an episode workspace and run its hidden tests.

Why this script exists. Trial 4c37bcc4637aae7c84950a51 returned "both passed" for tb-lean4-proof, yet
the base leg's own artifact still holds p1 sorry=3, p2 sorry=3, p3 sorry=2 -- and the oracle really does
look for sorries (test_proofs_complete_no_sorry asserts `not in content`, and
test_proofs_compile_without_warnings fails on a `declaration uses 'sorry'` warning). A pass alongside
three untouched sorries is either evidence that the grader never saw those files, or evidence that the
workspace the tests ran against was not the workspace snapshotted. One of the two has to be wrong, and
this session has already been burned twice by a vacuous grader: the /app paths that made every file test
loop over nothing, and two off-by-one bugs found only because the test was checked before the model.

So the criterion is reproduced rather than argued. For each leg artifact named here it writes the
episode's files to a temporary directory, runs the manifest's oracle tests there with pytest, and prints
each test's outcome next to the sorry count actually present in those files.

Usage:  python tools/repro-lean4-grader.py [trial_id ...]
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "trials" / "manifests" / "lean4-proof.json"
TRIALS = ROOT / "trials"
DEFAULT_TRIAL = "4c37bcc4637aae7c84950a51"


def oracle_tests() -> str:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    groups = data.get("groups") or []
    cases = list(data.get("cases") or [])
    for group in groups:
        cases.extend(group.get("cases") or [])
    if not cases:
        raise SystemExit("manifest has no cases")
    return cases[0]["oracle"]["tests_code"]


def run_leg(trial_id: str, tests_code: str) -> list[str]:
    """Materialise one leg and report what its grader actually says."""
    artifact = TRIALS / trial_id / "tb-lean4-proof.base.json"
    if not artifact.is_file():
        return [f"{trial_id}: no base artifact at {artifact}"]
    data = json.loads(artifact.read_text(encoding="utf-8"))
    files = data.get("files") or {}

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        for rel, body in files.items():
            target = tmp / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")

        sorries = {n: files.get(f"data/{n}", "").count("sorry")
                   for n in ("p1.lean", "p2.lean", "p3.lean")}
        print(f"--- {trial_id} ---")
        print(f"  sorry counts in the snapshotted workspace: {sorries}")
        print(f"  files present: {len(files)}")

        test_file = tmp / "test_repro.py"
        test_file.write_text(tests_code, encoding="utf-8")
        # Use the driver's own grader environment. Without this the reproduction cannot confirm the
        # fix it was written to check: the first version inherited PATH, so every Lean-dependent test
        # failed on "failed to execute 'git'" and the run proved only that the trap still exists.
        sys.path.insert(0, str(ROOT))
        import workspace_driver as wd
        proc = subprocess.run(
            # --tb=line: one complete reason per failure instead of truncated summary lines. Two of
            # the five failures had no readable cause at all under the default traceback mode, which is
            # how a test whose assertion plainly holds looked broken.
            [sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=line", str(test_file)],
            cwd=str(tmp), capture_output=True, text=True, timeout=600, env=wd._grader_env(),
        )
        tail = (proc.stdout or "") + (proc.stderr or "")
        for line in tail.splitlines():
            stripped = line.strip()
            if (stripped.startswith(("FAILED", "PASSED", "ERROR", "/")) or " passed" in stripped
                    or " failed" in stripped or stripped.startswith("E ")):
                print(f"  pytest | {stripped[:400]}")
        return []


def main() -> int:
    trial_ids = sys.argv[1:] or [DEFAULT_TRIAL]
    tests_code = oracle_tests()
    print(f"oracle tests_code: {len(tests_code)} chars, {tests_code.count('def test_')} test function(s)")
    problems: list[str] = []
    for trial_id in trial_ids:
        problems.extend(run_leg(trial_id, tests_code))
    for problem in problems:
        print(f"FAIL  {problem}")
    print(f"PROBLEMS: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
