"""Build a SelfEdit trial manifest from cloned Terminal-Bench tasks.

Provenance rule (EVALUATION.md): do not invent tasks.  Every case here is copied out of
bench/external/terminal-bench-1/original-tasks/<id>/ -- the instruction from task.yaml and
the official criterion from tests/test_outputs.py -- so the manifest records a real source,
a real version and a real grader instead of a synthetic analogue.

Two mechanical adaptations, both forced by the harness rather than by taste:

  * Terminal-Bench tests address files by absolute path under /app (the Docker WORKDIR).
    workspace_driver.grade_workspace runs the tests with cwd = the episode's workspace root,
    so "/app/x" becomes "x".  Nothing else about the test is touched.
  * Tasks that need a toolchain, a package manager or an image do not port to a file
    workspace at all.  solve-sudoku is excluded for that reason and a better one: it hands
    the agent a JPEG (task-deps/sudoku.jpeg) and this model has no vision.

Usage:  python tools/make-tb-manifest.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"
OUT = ROOT / "trials" / "manifests" / "terminal-bench-portable-3.json"

# (task dir, case id, max_steps, held_out, {workspace rel: repo rel})
#
# held_out is the transfer question: the editor has seen the 2048 episode, not these.
# tb-huarong-dao is the one marked held_out so a promotion cannot rest on a case the edit
# was built against -- it is a sliding-block puzzle, the same family as 2048.
#
# The fixture map exists because Terminal-Bench tasks lay their inputs out inside the Docker
# image, not next to task.yaml.  organization-json-generator's Dockerfile does
#   COPY departments.csv /app/data/  (x3) and  COPY schema.json /app/
# so the port has to reproduce that layout or the instruction points at files that are not
# there.  Its test imports only json/pathlib/collections, so no pip dependency follows.
PICKS = [
    ("regex-log", "tb-regex-log", 12, False, {}),
    ("ilp-solver", "tb-ilp-solver", 12, False, {}),
    ("huarong-dao-solver", "tb-huarong-dao", 16, True, {}),
    ("organization-json-generator", "tb-organization-json", 16, False, {
        "data/departments.csv": "departments.csv",
        "data/employees.csv": "employees.csv",
        "data/projects.csv": "projects.csv",
        "schema.json": "schema.json",
    }),
]

# Tasks deliberately left out, with the reason, so the next reader does not re-derive it.
# Per-case token ceiling, and the reason each number is what it is.
#
# Baseline f6eee600631e7d40ad5476fd threw tb-regex-log out as invalid: it spent 23982
# completion tokens against a 24000 ceiling, tripped budget_wall without
# contract_budget_exhausted, and the pair was discarded with "parent identity or effective
# budget not confirmed".  The SAME case had passed at 21391 tokens in 689c5f9eb74b59aa54307c01
# on the same engine.  So the ceiling, not the model, decided the verdict -- which is the
# harness deciding things again, the third trial in a row lost to infrastructure rather than
# to the edit.  regex-log is an "easy" Terminal-Bench task that this model rambles through
# (21391 then 23982 tokens for one regex), so it gets room.
MAX_TOKENS = {
    "tb-regex-log": 48000,
    "tb-ilp-solver": 24000,
    "tb-huarong-dao": 24000,
    "tb-organization-json": 32000,
}

# Total bundle budget.  Was 100000; three cases spent 121263 and stopped the run before
# tb-organization-json -- the only HARD case in the package, and the one added precisely to
# find a reproducible failure -- ever started.  Raised so the hard case is reachable.
MAX_TOTAL_TOKENS = 250000

EXCLUDED = {
    "solve-sudoku": "needs an image (task-deps/sudoku.jpeg); the model has no vision",
    "3d-model-format-legacy": "needs cmake and a C++ toolchain in the sandbox",
    "build-tcc-qemu": "needs a full build of tcc + qemu",
    "caffe-cifar-10": "needs caffe and a training run",
    "jsonl-aggregator": "portable, but its fixture is produced by task-deps/generate_records.py, "
                        "so the case would need the generator run first",
}


def read_text(path: Path) -> str:
    """Read as UTF-8.  PowerShell 5.1 reads these files as ANSI and shows mojibake
    (the Huarong Dao docstring 'h\u00d7w' arrives as 'h\u0413\u2014w'), so the encoding is
    pinned here rather than left to the platform default."""
    return path.read_text(encoding="utf-8")


def instruction_of(task_yaml: str) -> str:
    """Pull the `instruction:` block out of task.yaml without a YAML dependency.

    The block scalar is introduced by `|`, `|-`, `|+` or `>+`; its body runs until the first
    line that is not indented.  That is the whole of YAML's block-scalar rule we rely on.
    """
    match = re.search(r"(?m)^instruction:\s*[|>][-+]?\s*\r?\n(.*?)(?=^[^\s]|\Z)",
                      task_yaml, re.DOTALL)
    if not match:
        raise SystemExit("no instruction block found")
    body = match.group(1)
    # Strip the common indentation YAML implies for a block scalar.
    lines = body.split("\n")
    indents = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
    pad = min(indents) if indents else 0
    return "\n".join(line[pad:] if line.strip() else "" for line in lines).strip() + "\n"


def tests_of(test_path: Path) -> str:
    """The official criterion, verbatim apart from the /app prefix."""
    text = read_text(test_path)
    return text.replace('"/app/', '"').replace("'/app/", "'")


def de_app(text: str) -> str:
    """Rewrite /app/... to a workspace-relative path.

    Terminal-Bench addresses files by absolute path under /app, the Docker WORKDIR.
    workspace_driver.grade_workspace runs the tests with cwd = the episode's workspace root,
    so the port has to say the same thing on both sides.  Baseline 689c5f9eb74b59aa54307c01
    proved this was load-bearing: tb-huarong-dao's instruction still said /app/solution.json,
    the agent wrote there, _safe_path raised 'path escapes the workspace', and the episode
    died instead of grading.
    """
    return text.replace("/app/", "")


def main() -> None:
    cases = []
    for task_id, case_id, max_steps, held_out, files in PICKS:
        directory = TASKS / task_id
        task_yaml = read_text(directory / "task.yaml")
        test_path = directory / "tests" / "test_outputs.py"
        if not test_path.is_file():
            raise SystemExit(f"missing tests for {task_id}")
        category = (re.search(r"(?m)^category:\s*(.+)$", task_yaml) or [None, "?"])[1].strip()
        difficulty = (re.search(r"(?m)^difficulty:\s*(.+)$", task_yaml) or [None, "?"])[1].strip()
        fixtures = {}
        for workspace_rel, repo_rel in files.items():
            source = directory / repo_rel
            if not source.is_file():
                raise SystemExit(f"{task_id}: missing fixture {repo_rel}")
            fixtures[workspace_rel] = read_text(source)
        cases.append({
            "id": case_id,
            "tb_task": task_id,
            "tb_category": category,
            "tb_difficulty": difficulty,
            "held_out": held_out,
            "graders": [{"id": "workspace_tests"}],
            "input": {
                "task": de_app(instruction_of(task_yaml)),
                "files": fixtures,
                "capture_checkpoints": True,
                "step_tokens": 6000,
                "max_steps": max_steps,
            },
            "max_tokens": MAX_TOKENS[case_id],
            "oracle": {"tests_code": tests_of(test_path)},
        })

    manifest = {
        "name": "terminal-bench-portable-3",
        "promotion": "diagnostic",
        "note": (
            "Three Terminal-Bench tasks ported into the workspace driver.  Source: "
            "arXiv 2601.11868 (Merrill, Shaw, Carlini et al., 'Terminal-Bench: Benchmarking "
            "Agents on Hard, Realistic Tasks in Command Line Interfaces', v1 17 Jan 2026) and "
            "github.com/harbor-framework/terminal-bench-1, folder original-tasks/.  The "
            "instruction is copied from each task.yaml and the grader is that task's own "
            "tests/test_outputs.py, so the criterion is the published one, not ours.\n"
            "\n"
            "Why these three: they are the portable subset.  Terminal-Bench's own harness needs "
            "Docker and uv and this machine has neither (Get-Command docker/uv/tb -> MISSING), so "
            "tasks are ported into workspace_driver instead.  A task ports when its oracle is a "
            "pytest over produced files and it needs no toolchain.  solve-sudoku is excluded "
            "twice over: it needs cmake-free tooling AND it hands the agent a JPEG, and this "
            "model has no vision.\n"
            "\n"
            "Cost note, and it is the reason this manifest exists.  Terminal-Bench gives the "
            "agent max_agent_timeout_sec: 900 per task.  Our 2048 episode ran 8524 s -- 9.5x the "
            "published budget -- and the paper runs every (model, agent) pair at least five times "
            "(32,155 trials over 6 agents x 16 models).  A 2.4 h episode at n=1 is below the "
            "published minimum, which is exactly what broke the 9a0fbe97 promotion: its "
            "csv-multiline win (1341 -> 883) did not reproduce (1341 -> 1295) on the same engine "
            "with the same weights.\n"
            "\n"
            "tb-huarong-dao is marked held_out: it is a sliding-block puzzle, the same family as "
            "the 2048 episode the edits were built against, so it is the one case that asks "
            "whether anything learned there transfers."
        ),
        "source": "github.com/harbor-framework/terminal-bench-1 @ main, original-tasks/",
        "max_tokens": 24000,
        "reasoning_effort": "max",
        "reasoning_budget_tokens": 4000,
        "budget": {"max_total_tokens": MAX_TOTAL_TOKENS},
        "groups": [{"id": "tb",
                    "defaults": {"driver": {"id": "workspace", "version": "1"}},
                    "cases": cases}],
        "excluded_tasks": EXCLUDED,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for case in cases:
        print(f"  {case['id']:<22} category={case['tb_category']:<18} "
              f"difficulty={case['tb_difficulty']:<7} held_out={str(case['held_out']):<5} "
              f"max_tokens={case['max_tokens']:<6} "
              f"tests_code={len(case['oracle']['tests_code'])} chars "
              f"fixtures={sorted(case['input']['files'])}")


if __name__ == "__main__":
    main()