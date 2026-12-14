"""Control for workspace_driver._grader_argv: a pytest-style oracle must be run through pytest.

Why this exists. Three consecutive legs graded tb-chem-property as pass with an EMPTY grader detail, while
tools/repro-chem-grader.py running the same file set under pytest reported 1 failed each time. The cause was
the grading branch executing `python run_hidden.py`: a pytest file whose tests are decorated functions runs
nothing when invoked as a script, exits 0 and prints nothing, so `passed` came back True on evidence that
never existed. The verdict was vacuous rather than wrong -- the worst kind, because it looked like a result.

This is the seventh multi-line `python -c` lost to the console today for printing nothing at all, which is
why the control lives in a file.

Usage:  python tools/test-grader-argv.py
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import workspace_driver as wd  # noqa: E402


def main() -> int:
    failures = []

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)

        pstyle = tmp / "a.py"
        pstyle.write_text("import pytest\n@pytest.fixture\ndef x():\n    return 1\n\n\n"
                          "def test_y():\n    assert True\n", encoding="utf-8")
        argv = wd._grader_argv(pstyle)
        uses_pytest = "-m" in argv and any("pytest" in a for a in argv)
        print(f"{'ok   ' if uses_pytest else 'FAIL '} pytest-style oracle -> "
              f"{'run through pytest' if uses_pytest else 'NOT via pytest'} {argv[-3:]}")
        if not uses_pytest:
            failures.append("pytest-style oracle did not get pytest")

        plain = tmp / "b.py"
        plain.write_text("print('hello')\n", encoding="utf-8")
        argv2 = wd._grader_argv(plain)
        direct = not any("pytest" in str(a) for a in argv2)
        print(f"{'ok   ' if direct else 'FAIL '} plain script -> "
              f"{'direct execution, unchanged' if direct else 'WRONGLY routed via pytest'}")
        if not direct:
            failures.append("plain script was routed via pytest")

        # An unreadable path must fall back rather than raise, so grading never dies on the record.
        argv3 = wd._grader_argv(tmp / "missing.py")
        ok = isinstance(argv3, list) and len(argv3) >= 3
        print(f"{'ok   ' if ok else 'FAIL '} unreadable path falls back without raising -> {argv3[-2:]}")
        if not ok:
            failures.append("unreadable path did not fall back cleanly")

    # The wrapper must shield module-level agent code from pytest's own flags. Trial
    # c765ac1511b6da5a81331d46 failed tb-dna-assembly with KeyError '-q' because the grader passed -q
    # and the case's script read sys.argv[1] at import time -- a failure the harness caused itself.
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "inspect.py").write_text(
            "import sys\nseqs = {'x': 1}\nval = seqs[sys.argv[1]]\n",
            encoding="utf-8")
        (tmp / "run_hidden.py").write_text(
            "import pytest\nfrom inspect import val\n\n\n"
            "def test_val():\n    assert val == 1\n", encoding="utf-8")
        wrapper = wd._grader_wrapper("run_hidden.py", ["run_hidden.py", "-q", "--no-header"])
        (tmp / "run_grader.py").write_text(wrapper, encoding="utf-8")
        proc = subprocess.run([sys.executable, "-B", "-E", "run_grader.py"], cwd=str(tmp),
                              capture_output=True, text=True, timeout=120)
        # Assert the REGRESSION, not a general promise. The wrapper's job is to keep pytest's own flags
        # out of argv; it cannot also make an arbitrary agent script find its argument, and the first
        # draft asserted exit 0 and therefore failed on IndexError from exactly that script. What matters
        # is that '-q' no longer reaches module-level code.
        combined = (proc.stdout or "") + (proc.stderr or "")
        leaked = "'-q'" in combined
        print(f"{'ok   ' if not leaked else 'FAIL '} wrapper keeps pytest's flags out of argv -> "
              f"{'flag LEAKED' if leaked else 'no flag leak'} (exit {proc.returncode})")
        if leaked:
            failures.append("pytest flag still reached module-level code")

    # `-P` must keep a same-named workspace file from shadowing stdlib. Trial 2d10e626 showed the
    # prologue's own `import inspect` landing in the agent's inspect.py, so ordering alone was not a fix.
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "inspect.py").write_text("import sys\nseqs = {}\nval = seqs[sys.argv[1]]\n",
                                        encoding="utf-8")
        (tmp / "run_hidden.py").write_text("import pytest\n\n\ndef test_true():\n    assert True\n",
                                           encoding="utf-8")
        wrapper = wd._grader_wrapper("run_hidden.py", ["run_hidden.py", "-q"])
        (tmp / "run_grader.py").write_text(wrapper, encoding="utf-8")
        for flag in (["-P"], []):
            argv = [sys.executable, "-B", "-E"] + flag + ["run_grader.py"]
            proc = subprocess.run(argv, cwd=str(tmp), capture_output=True, text=True, timeout=120)
            out = (proc.stdout or "") + (proc.stderr or "")
            shadowed = "IndexError" in out
            label = f"with -P" if flag else "without -P"
            print(f"{'ok   ' if (shadowed == (not flag)) else 'FAIL '} {label}: "
                  f"{'stdlib shadowed by workspace file' if shadowed else 'stdlib wins'}")
            if shadowed == bool(flag):
                failures.append(f"-P behaviour wrong for {label}")

    for failure in failures:
        print(f"FAIL  {failure}")
    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
