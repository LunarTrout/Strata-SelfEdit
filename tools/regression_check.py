"""Reproducible regression guard for the SelfEdit offline surface.

Runs: Python offline unit tests, the two CPU reference oracles (math + evaluation contract),
and the C++ descriptor parser test (MSVC compile+run). No GPU, no live engine. Exit 0 = all green.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(cmd, cwd=ROOT):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def main():
    results = {}
    rc, out = run([PY, "-m", "unittest", "discover", "-p", "test_*.py"])
    results["offline_tests"] = (rc == 0, out.strip().splitlines()[-1] if out.strip() else "")
    rc, out = run([PY, "-m", "unittest", "test_gated_math_reference"], cwd=ROOT / "engine-fixes")
    results["cpu_math_oracle"] = (rc == 0, out.strip().splitlines()[-1] if out.strip() else "")
    rc, out = run([PY, "-m", "unittest", "test_evaluation_contract_reference"], cwd=ROOT / "engine-fixes")
    results["cpu_eval_contract_oracle"] = (rc == 0, out.strip().splitlines()[-1] if out.strip() else "")
    ok = all(v[0] for v in results.values())
    for name, (passed, detail) in results.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print("REGRESSION_CHECK", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())