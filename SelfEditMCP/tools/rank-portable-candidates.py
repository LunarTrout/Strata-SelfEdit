"""Intersect the survey's portable list with a mechanical dependency check to name real candidates.

The task names come from tools/survey-hard-tasks.py output (copied, not invented); the dependency test reuses
check-portable-deps logic so each name is either importable here or not.

Usage:  python tools/rank-portable-candidates.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

NAMES = [
    "sparql-university", "causal-inference-r", "mcmc-sampling-stan", "sam-cell-seg",
    "extract-moves-from-video", "organization-json-generator", "play-zork", "play-zork-easy",
    "leelachess0-pytorch-conversion", "llm-inference-batching-scheduler", "stable-parallel-kmeans",
    "model-extraction-relu-logits", "rare-mineral-allocation", "hf-train-lora-adapter", "train-fasttext",
    "word2vec-from-scratch", "find-official-code", "bn-fit-modify", "chem-property-targeting",
    "neuron-to-jaxley-conversion", "parallel-particle-simulator", "parallelize-graph",
    "fix-code-vulnerability", "run-pdp11-code", "vul-flink", "cancel-async-tasks", "circuit-fibsqrt",
    "make-doom-for-mips", "make-mips-interpreter", "polyglot-rust-c", "regex-chess", "reverse-engineering",
    "torch-pipeline-parallelism", "torch-tensor-parallelism", "write-compressor", "configure-git-webserver",
    "install-windows-3.11", "install-windows-xp", "video-processing",
]

STDLIB = {"pathlib", "sys", "json", "re", "os", "time", "inspect", "math", "random", "typing", "subprocess",
          "collections", "itertools", "functools", "datetime", "hashlib", "csv", "tempfile", "copy", "string"}


def missing_imports(directory: Path) -> list[str]:
    import ast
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
    local = {path.stem for path in directory.rglob("*.py")}
    return sorted(name for name in names - STDLIB - local - {"numpy"}
                  if importlib.util.find_spec(name) is None)


def main() -> int:
    tasks = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"
    clean, blocked = [], []
    for name in NAMES:
        directory = tasks / name
        if not directory.is_dir():
            continue
        missing = missing_imports(directory)
        (blocked if missing else clean).append((name, missing))
    print(f"dep-clean candidates: {len(clean)}")
    for name, _ in clean:
        print(f"  {name}")
    print(f"\nblocked by a missing package: {len(blocked)}")
    for name, missing in blocked:
        print(f"  {name:<34} {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
