"""Control for grade_workspace: it must use the live workspace when one is named, and fall back otherwise.

Why this test exists. The in-place branch was added after measuring that carrying binaries through the
snapshot would cost gigabytes per artifact -- this project's snapshot keeps 102 324 text files (608 MB)
while skipping 37 645 binaries over a 7.46 GB tree. So grading now prefers result['workspace']. Two
things then need proving, because a branch that silently never fires is worse than no branch:

1. IN-PLACE. When `workspace` names a real directory, the hidden tests must run there. Observable: the
   grader writes run_hidden.py into its root, so that file appearing inside the live workspace proves
   the branch fired -- and a marker placed beforehand stays visible to the tests, which a fresh temp
   copy would have hidden.
2. FALLBACK. With no `workspace` key, grading must still work exactly as before by re-materialising
   result['files'] into a temporary directory. That is what keeps the change additive and reversible
   rather than a signature change every caller had to adopt.

Usage:  python tools/test-grade-in-place.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import workspace_driver as wd  # noqa: E402


IN_PLACE_TEST = ("from pathlib import Path\n"
                 "assert Path('marker.txt').is_file(), 'marker not visible -- graded somewhere else'\n")

FALLBACK_TEST = ("from pathlib import Path\n"
                 "assert Path('data/answer.txt').read_text().strip() == 'hello', 'snapshot not rebuilt'\n")


def make_case(needs_marker: bool) -> dict:
    """A minimal workspace case whose hidden test can tell which branch graded it.

    The two modes need different assertions, and getting that wrong cost a run: the first version gave
    every case the marker-requiring test, so both fallback cases failed on an absent marker.txt -- a
    failure of the test rather than of the code, since the fallback rebuilds ONLY result['files'] by
    design and never sees a file that lives solely in the episode workspace.
    """
    return {"oracle": {"tests_code": IN_PLACE_TEST if needs_marker else FALLBACK_TEST},
            "input": {}}


def main() -> int:
    failures = []

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        case = make_case(True)
        (tmp / "data").mkdir(parents=True, exist_ok=True)
        (tmp / "data" / "answer.txt").write_text("hello\n", encoding="utf-8")
        (tmp / "marker.txt").write_text("present\n", encoding="utf-8")

        # 1. In-place: result names the live workspace.
        passed, detail = wd.grade_workspace(case, {"workspace": str(tmp), "files": {}})
        if not passed:
            failures.append(f"in-place grading failed: {detail[:160]}")
        if not (tmp / "run_hidden.py").is_file():
            failures.append("run_hidden.py was not written into the live workspace -- branch did not fire")
        else:
            print("ok    in-place grading used the live workspace (run_hidden.py written there)")

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        case = make_case(False)
        # No `workspace` key at all: the fallback must re-materialise result['files'] and pass.
        passed, detail = wd.grade_workspace(case, {"files": {"data/answer.txt": "hello\n"}})
        if not passed:
            failures.append(f"fallback grading failed: {detail[:160]}")
        else:
            print("ok    fallback grading re-materialised the snapshot and passed")

    # 2b. A `workspace` pointing at a directory that no longer exists must fall back rather than crash.
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        case = make_case(False)
        passed, detail = wd.grade_workspace(
            case, {"workspace": str(tmp / "gone"), "files": {"data/answer.txt": "hello\n"}})
        if not passed:
            failures.append(f"stale workspace path did not fall back cleanly: {detail[:160]}")
        else:
            print("ok    stale workspace path fell back instead of raising")

    # graded_root_listing must report what the grader saw, and must degrade to [] rather than raise.
    from trials_runner import graded_root_listing
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "solution.py").write_text("x = 1\n", encoding="utf-8")
        (tmp / "resources").mkdir()
        (tmp / "resources" / "data.json").write_text("{}", encoding="utf-8")
        listing = graded_root_listing({"workspace": str(tmp)})
        ok = listing == ["resources/data.json", "solution.py"]
        print(f"{'ok   ' if ok else 'FAIL '} graded_root_listing sees nested files -> {listing}")
        if not ok:
            failures.append(f"listing was {listing}")

        # The cap check has to live INSIDE this block: the first draft put it after the with-statement,
        # so tmp was already gone, is_dir() answered False and the listing came back [] -- a failure of
        # the test's own scoping rather than of the function. It caught that on the first run.
        capped = graded_root_listing({"workspace": str(tmp)}, limit=1)
        ok_cap = len(capped) == 2 and capped[1].startswith("... ")
        print(f"{'ok   ' if ok_cap else 'FAIL '} the cap reports how many were omitted -> {capped}")
        if not ok_cap:
            failures.append(f"capped listing was {capped}")

    empty = graded_root_listing({})
    stale = graded_root_listing({"workspace": "/no/such/root"})
    ok = empty == [] and stale == []
    print(f"{'ok   ' if ok else 'FAIL '} missing and stale workspace paths degrade to [] -> "
          f"{empty}, {stale}")
    if not ok:
        failures.append("degraded listing")

    for failure in failures:
        print(f"FAIL  {failure}")
    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
