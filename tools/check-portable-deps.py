"""Check each 'portable' Terminal-Bench task's declared dependencies against what this machine can import.

Why this exists. The survey counted thirty-nine portable tasks, but sparql-university needs rdflib and
stable-parallel-kmeans needs scikit-learn, neither installed. That count should be checked mechanically rather than
by reading Dockerfiles one at a time.

Imports are resolved with find_spec so nothing is executed; third-party names in Dockerfile pip lists are mapped
to their import names where they differ.

Usage:  python tools/check-portable-deps.py
"""

from __future__ import annotations

import ast
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"

# pip distribution name -> importable module name, for the cases where they differ.
IMPORT_NAME = {
    "scikit-learn": "sklearn", "opencv-python": "cv2", "pillow": "PIL", "beautifulsoup4": "bs4",
    "pyyaml": "yaml", "python-dateutil": "dateutil", "requests": "requests",
}


def declared_imports(directory: Path) -> set[str]:
    names: set[str] = set()
    for test in sorted((directory / "tests").glob("*.py")) if (directory / "tests").is_dir() else []:
        try:
            tree = ast.parse(test.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names.add(node.module.split(".")[0])
    dockerfile = directory / "Dockerfile"
    if dockerfile.is_file():
        text = dockerfile.read_text(encoding="utf-8", errors="replace")
        for line in re.findall(r"(?m)^\s*([a-z0-9_.\-]+)==", text):
            names.add(IMPORT_NAME.get(line.lower(), line.lower().replace("-", "_")))
    return names


def main() -> int:
    candidates = sorted(p for p in TASKS.iterdir() if p.is_dir())
    rows = []
    for directory in candidates:
        imports = declared_imports(directory) - {"pathlib", "sys", "inspect", "json", "re", "time", "os", "numpy"}
        # Names that resolve to a file inside the task are its own modules, not third-party dependencies:
        # the first run counted 'agent', 'run' and 'attack' as missing packages.
        local = {path.stem for path in directory.rglob("*.py")}
        missing = sorted(name for name in imports
                         if name not in local and importlib.util.find_spec(name) is None)
        rows.append((directory.name, sorted(imports), missing))

    blocked = [row for row in rows if row[2]]
    print(f"task dirs scanned: {len(rows)}; with a dependency this machine lacks: {len(blocked)}")
    for name, imports, missing in blocked[:18]:
        print(f"  {name:<34} missing={missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
