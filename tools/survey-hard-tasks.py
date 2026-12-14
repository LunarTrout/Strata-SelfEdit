"""Survey the hard Terminal-Bench tasks and report which ones this machine can actually run.

Why a survey before porting. Twenty-four of 241 tasks are marked hard, and porting one that needs a
toolchain we do not have produces a GAP that has to be recorded anyway -- tb-feal-linear needed C files
and tb-movie-helper generated its fixtures inline, and both shipped with a written gap note rather than a
false claim of readiness. So the feasible set is measured first, and the infeasible set is named instead
of discovered later inside a failing episode.

What counts as portable here. A task is judged on what its tests need to execute: python3 plus whatever
the test file imports, and any shell command in its installation block. gcc/clang/make are ABSENT on this
machine (verified), git exists only under WindowsApps, and Lean/Mathlib are installed. Anything requiring
apt-get, docker-in-docker services or a C compiler is reported with the specific missing tool.

Usage:  python tools/survey-hard-tasks.py [--category NAME]
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"

# Tools whose absence decides portability, each mapped to how it would be satisfied.
KNOWN_TOOLS = ("gcc", "clang", "make", "cmake", "cargo", "go", "java", "node", "npm", "pip",
               "apt-get", "docker", "git", "lake", "lean")


def read_task(path: Path) -> dict:
    """Pull the few fields that decide portability out of a task.yaml, without a YAML library."""
    text = path.read_text(encoding="utf-8", errors="replace")

    def field(name: str) -> str:
        match = re.search(rf"(?m)^{name}:\s*(.*)$", text)
        return (match.group(1).strip() if match else "")

    # Block scalars carry their body on following lines; a one-line match truncates them.
    instruction = field("instruction")
    if instruction.startswith(("|", ">")):
        body = []
        for line in text.splitlines():
            if line.startswith("  ") and instruction and not re.match(r"^\S+:", line):
                body.append(line.strip())
        instruction = " ".join(body)

    return {
        "name": path.parent.name,
        "category": field("category"),
        "difficulty": field("difficulty"),
        "instruction_chars": len(instruction),
        "text": text,
    }


def missing_tools(text: str) -> list[str]:
    """Name the tools a task's installation or tests reference that this machine lacks."""
    absent = {"gcc", "clang", "make", "cmake", "cargo", "go", "java", "npm", "apt-get", "docker"}
    found = {tool for tool in KNOWN_TOOLS if re.search(rf"\b{re.escape(tool)}\b", text)}
    return sorted(found & absent)


def main() -> int:
    only = None
    if "--category" in sys.argv:
        only = sys.argv[sys.argv.index("--category") + 1]

    if not TASKS.is_dir():
        print(f"FAIL  no task directory at {TASKS}")
        return 1

    tasks = [read_task(p / "task.yaml") for p in sorted(TASKS.iterdir()) if (p / "task.yaml").is_file()]
    hard = [t for t in tasks if t["difficulty"] == "hard" and (only is None or t["category"] == only)]

    print(f"tasks on disk: {len(tasks)}   hard: {sum(1 for t in tasks if t['difficulty'] == 'hard')}"
          f"   surveyed here: {len(hard)}")
    counts = Counter(t["category"] for t in hard)
    print("hard by category:", dict(counts.most_common()))
    print()

    portable, blocked = [], []
    for task in sorted(hard, key=lambda t: (t["category"], t["name"])):
        gaps = missing_tools(task["text"])
        row = (task, gaps)
        (blocked if gaps else portable).append(row)

    print(f"--- portable ({len(portable)}) ---")
    for task, _ in portable:
        print(f"  {task['name']:<34} {task['category']:<22} instruction={task['instruction_chars']:>6} chars")
    print()
    print(f"--- need a tool this machine lacks ({len(blocked)}) ---")
    for task, gaps in blocked:
        print(f"  {task['name']:<34} needs {', '.join(gaps)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
