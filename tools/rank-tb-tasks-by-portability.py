"""Rank Terminal-Bench tasks by whether their official tests need fixtures or packages.

Usage:  python tools/rank-tb-tasks-by-portability.py [--limit 10]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10)
    options = parser.parse_args()

    rows = []
    for task in sorted(TASKS.iterdir()):
        tests_dir = task / "tests"
        code = "".join(p.read_text(encoding="utf-8", errors="replace") for p in tests_dir.glob("*.py")) if tests_dir.exists() else ""
        imports = sorted(set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", code, flags=re.M)))
        needs_file = bool(re.search(r"\.npy|\.csv|\.json|open\(|Path\(", code))
        rows.append((len(imports), needs_file, task.name, imports))
    rows.sort(key=lambda item: (item[1], item[0]))
    for count, needs_file, name, imports in rows[: options.limit]:
        print(f"{name:<34} file_depends {str(needs_file):<5} imports {count} {imports[:6]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
