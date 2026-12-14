"""Name tasks that could actually be measured here: clean imports, present inputs, no missing runtime.

Why this exists. bn-fit-modify was ported without checking that the CSV its instruction names exists anywhere in
the snapshot, which made its reading meaningless. This filter checks three things mechanically instead.

For every task directory: imports from tests resolve locally; every /app/<file> mentioned in the instruction has a
matching file in the task tree (or is produced by the task itself); and the Dockerfile/instruction do not require a
tool this machine lacks (compilers, R, java, ffmpeg).

Usage:  python tools/rank-truly-portable.py
"""

from __future__ import annotations

import ast
import importlib.util
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"
STDLIB = {"pathlib", "sys", "json", "re", "os", "time", "inspect", "math", "random", "typing", "subprocess",
          "collections", "itertools", "functools", "datetime", "hashlib", "csv", "tempfile", "copy", "string",
          "numpy", "scipy", "pandas"}


def instruction_text(directory: Path) -> str:
    path = directory / "task.yaml"
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"(?ms)^instruction:\s*\|-?\n(.*?)(?=^\w+:\n|\Z)", text)
    return match.group(1) if match else text


def missing_imports(directory: Path) -> list[str]:
    names: set[str] = set()
    tests = directory / "tests"
    if tests.is_dir():
        for test in sorted(tests.glob("*.py")):
            try:
                tree = ast.parse(test.read_text(encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names.add(node.module.split(".")[0])
    local = {path.stem for path in directory.rglob("*") if path.is_file()}
    return sorted(name for name in names - STDLIB
                  if importlib.util.find_spec(name) is None and not any(name in item for item in local))


def missing_runtimes(directory: Path) -> list[str]:
    blob = (instruction_text(directory) + (directory / "Dockerfile").read_text(
        encoding="utf-8", errors="replace") if (directory / "Dockerfile").is_file() else "").lower()
    tools = {"gcc": "gcc", "make": "make", "cargo": "cargo", "rustc": "rustc", "javac": "javac",
             " R ": "Rscript", "bnlearn": "Rscript", "ffmpeg": "ffmpeg", "verilator": "verilator"}
    return sorted(name for key, name in tools.items() if key in blob and shutil.which(name) is None)


def missing_inputs(directory: Path) -> list[str]:
    present = {path.name.lower() for path in directory.rglob("*") if path.is_file()}
    refs = set(re.findall(r"/app/([A-Za-z0-9_.\-]+)", instruction_text(directory)))
    return sorted(name for name in refs if name.lower() not in present)


def main() -> int:
    truly, near = [], []
    for directory in sorted(p for p in TASKS.iterdir() if p.is_dir()):
        imports = missing_imports(directory)
        runtimes = missing_runtimes(directory)
        inputs = missing_inputs(directory)
        problems = imports + runtimes + inputs
        if not problems:
            truly.append(directory.name)
        elif len(problems) == 1 and inputs:
            near.append((directory.name, inputs))
    print(f"tasks with nothing missing: {len(truly)}")
    for name in truly:
        print(f"  {name}")
    print(f"\ntasks missing only an input file: {len(near)}")
    for name, inputs in near[:12]:
        print(f"  {name:<34} absent={inputs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
