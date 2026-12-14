"""Emit a manifest of frontier-shaped hard tasks: proofs, cryptanalysis, science -- not puzzles.

Why this exists.  The whole session screened on BBEH, which is logic and word puzzles, and on agent
episodes, which are file manipulation.  Neither is where this model's published gap to the frontier
is largest: Artificial Analysis Xhigh puts HLE-Diamond at 11.1 per cent against Claude Fable 5.2
Max at 80.2, MLCR-AA at 5.6, Terminal-Bench-Science 0.1 at 5.2 and CritPt v2 Hard at 13.5.  So the
improvement question was being asked on cases where bare already passes about half the time.

The cloned Terminal-Bench repo does hold that material.  Parsing all 241 task.yaml files gives
mathematics/hard 6 and scientific-computing/hard 7.  The flagship is lean4-proof -- three theorem
statements given with sorry in place of the proof, needing Lean v4.21.0 plus Mathlib, a Lake
project, zero warnings and no exact?/apply? left in the final files.  Its fixtures are small text
(p1.lean 432 b, p2.lean 334 b, p3.lean 855 b) so content is not the blocker; the toolchain is.

Dependency survey against the Strata runtime interpreter (numpy and regex present; scipy, pandas,
Bio, rdkit, setuptools and pytest all MISSING) leaves exactly four hard tasks portable today:

  feal-linear-cryptanalysis    needs no imports at all
  dna-assembly                 stdlib only (pathlib, re, subprocess)
  model-extraction-relu-logits numpy
  movie-helper                 numpy plus statistics

The other four are excluded rather than guessed at: protein-assembly wants Bio,
chem-property-targeting wants rdkit, bn-fit-modify wants pandas plus scipy, and
feal-differential-cryptanalysis wants setuptools.  Excluding them keeps every verdict in this
manifest honest about what the machine can actually run.

Prompts and oracles are copied from each task.yaml rather than retyped, so provenance holds.

Usage:  python tools/make-frontier-hard-manifest.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks"
OUT = ROOT / "trials" / "manifests" / "frontier-hard-portable.json"

MAX_TOKENS = 24000

# Per-case ceilings, each justified by a measured wall rather than guessed.
#
# Trial 2022a7af0cda8e5236eb0542 graded tb-relu-extraction INVALID: finish 'length', truncated
# true, budget_wall true, completion 20756 (reasoning 18175) against the 24000 ceiling, and step 10
# was 'output limit exhausted' with repro.py half-written in its workspace.  So that one case is
# budget-bound while the other three finished inside theirs -- raising all four would answer a
# different question than hardness, so only the case that hit the wall is raised.
#
# EVALUATION.md: "заданный лимит сам по себе ничего не говорит о достаточности бюджета".  Until it
# is raised this case measures the ceiling, not the model.
PER_CASE_MAX_TOKENS = {
    "tb-relu-extraction": 48000,
    # Justified by trial 7e648b17cf6b16b5bb6cc99c, the first run whose cache key included `oracle` and
    # therefore actually re-measured. tb-feal-linear came back INVALID where an earlier cached run had
    # recorded a pass: finish 'length', truncated, step 12 'output limit exhausted' AND steps=12 equal to
    # steps at 12 of an ALLOWED 14 -- so tokens were the binding wall and steps were not -- with only its
    # three shipped fixtures left in the workspace, so no
    # deliverable was ever written. Its completion was 6696 tokens, well inside 24000, which is why this
    # raises tokens alone and leaves steps untouched: one variable at a time. If it fails again the
    # binding wall is steps, and that is the next edit rather than another doubling here.
    "tb-feal-linear": 48000,
}


def de_app(text: str) -> str:
    """Rewrite /app/... to a workspace-relative path.

    Terminal-Bench addresses files by absolute path under /app, the Docker WORKDIR, while
    workspace_driver runs tests with cwd at the episode's workspace root.  Baseline
    689c5f9eb74b59aa54307c01 proved this is load-bearing: tb-huarong-dao's instruction still said
    /app/solution.json, the agent wrote there, _safe_path raised 'path escapes the workspace', and
    the episode died instead of grading.  Reused verbatim from make-tb-manifest.py.
    """
    # TWO forms, because Terminal-Bench uses both. A "/app/x" path resolves by dropping the prefix,
    # but a BARE "/app" -- as in sys.path.append("/app") inside tb-relu-extraction -- survives that
    # first replace and points at a directory this machine does not have. Rewriting the quoted bare
    # form to "" makes it mean the working directory, which is where an agent-written module lives.
    return text.replace("/app/", "").replace('"/app"', '""')


# task_dir_name -> (case_id, max_steps, held_out, fixture map, dependency gap to record).
#
# The dependency gaps are recorded rather than hidden because gcc, clang, make and cl are ALL
# missing on this machine, as are scipy, pandas, Bio, rdkit and setuptools in the Strata runtime
# interpreter.  A case whose test needs one of those can fail for environment reasons that look
# like behavioural failure unless the manifest says which is which.
PICKS = {
    "dna-assembly": (
        "tb-dna-assembly", 16, True, {"sequences.fasta": "sequences.fasta"},
        "none -- stdlib only (pathlib, re, subprocess); its Dockerfile only COPYs the fixture",
    ),
    "model-extraction-relu-logits": (
        "tb-relu-extraction", 12, True, {"forward.py": "forward.py"},
        "numpy 2.2.5 required and present",
    ),
    "feal-linear-cryptanalysis": (
        "tb-feal-linear", 14, True,
        {"feal.c": "task-deps/feal.c", "decrypt.c": "task-deps/decrypt.c", "gen.py": "task-deps/gen.py"},
        "GAP: the Dockerfile runs 'gcc -O3' on two C files and pip-installs setuptools; neither "
        "gcc nor setuptools exists here, so pairs.txt must be produced another way or the case "
        "cannot run",
    ),
    "chem-property-targeting": (
        # Added after tools/survey-hard-tasks.py measured the 57 hard tasks: 39 are portable here and
        # this is one whose ONLY dependency is installed. Its test opens /app/resources/
        # test_molecules.json, which de_app_tests() rewrites to a workspace-relative path, so the
        # fixture ships at that same relative location.
        "tb-chem-property", 14, True,
        {"resources/test_molecules.json": "resources/test_molecules.json"},
        "rdkit required by the Dockerfile (pip install rdkit==2024.9.6) and PRESENT -- installed "
        "earlier this session along with numpy scipy pandas Bio setuptools pytest; no compiler needed",
    ),
    "movie-helper": (
        "tb-movie-helper", 12, True, {},
        "GAP: its Dockerfile installs numpy scipy cvxpy plus tmux git asciinema gcc g++ cmake and "
        "generates 60 data files inline; scipy is missing here and the fixtures are generated, "
        "not shipped",
    ),
}


def read_metadata(text: str, key: str):
    """Pull one top-level value out of a task.yaml without a YAML dependency.

    Handles BOTH shapes.  A short scalar (`difficulty: hard`) matches on its own line.  But
    `instruction:` is a BLOCK SCALAR -- it reads `instruction: |` and the text runs for many lines
    below.  Matching only to end of line captured the pipe character and every instruction came
    out 2 characters long, which is why this function now recognises `|`, `|-`, `|+`, `>` and `>-`
    and then takes everything up to the next top-level key at column zero, dedented by the block's
    own indentation.
    """
    match = re.search(r"(?m)^" + re.escape(key) + r":[ \t]*([^\n]*)$", text)
    if not match:
        return None
    rest = match.group(1).strip()
    if rest in {"", "|", "|-", "|+", ">", "->", ">-", ">+"} or (rest and rest[0] in "|>"):
        body_start = match.end()
        # The block runs until the next line that begins a top-level key at column zero.
        tail = text[body_start:]
        stop = re.search(r"(?m)^[A-Za-z_][A-Za-z0-9_]*:\s*", tail)
        block = tail[:stop.start()] if stop else tail
        lines = [line for line in block.split("\n")]
        indents = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
        base = min(indents) if indents else 0
        return "\n".join(line[base:] if line.strip() else "" for line in lines).strip()
    return rest


def main() -> None:
    cases = []
    for name, (case_id, max_steps, held_out, fixtures, deps) in PICKS.items():
        directory = TASKS / name
        task_yaml = directory / "task.yaml"
        if not task_yaml.is_file():
            raise SystemExit(f"{name}: no task.yaml")
        text = task_yaml.read_text(encoding="utf-8")
        instruction = read_metadata(text, "instruction")
        category = read_metadata(text, "category")
        difficulty = read_metadata(text, "difficulty")
        if difficulty != "hard":
            raise SystemExit(f"{name}: difficulty is {difficulty}, expected hard")
        if not instruction or len(instruction) < 40:
            raise SystemExit(f"{name}: instruction extracted as only "
                             f"{len(instruction or '')} chars -- block scalar unread")

        test_path = directory / "tests" / "test_outputs.py"
        if not test_path.is_file():
            raise SystemExit(f"{name}: no tests/test_outputs.py")

        file_map = {}
        for workspace_rel, repo_rel in fixtures.items():
            source = directory / repo_rel
            if not source.is_file():
                raise SystemExit(f"{name}: missing fixture {repo_rel}")
            file_map[workspace_rel] = source.read_text(encoding="utf-8")

        cases.append({
            "id": case_id,
            "tb_task": name,
            "tb_category": category,
            "tb_difficulty": difficulty,
            # Records the environment gap so a failure can be attributed rather than guessed at.
            "deps_note": deps,
            "why": f"{category}/{difficulty} in Terminal-Bench 2.0 (arXiv 2601.11868)",
            "held_out": held_out,
            "graders": [{"id": "workspace_tests"}],
            "input": {
                "task": de_app(instruction),
                "files": file_map,
                "capture_checkpoints": True,
                "step_tokens": 6000,
                "max_steps": max_steps,
                "fresh_replay": True,
            },
            "max_tokens": PER_CASE_MAX_TOKENS.get(case_id, MAX_TOKENS),
            "oracle": {"tests_code": de_app(test_path.read_text(encoding="utf-8"))},
        })

    manifest = {
        "name": "frontier-hard-portable",
        # diagnostic, not capability: the capability criterion needs 2 wins and has blocked
        # packages twice with "criterion unreachable: 0 win(s), 1 case(s) left, need 2".
        "promotion": "diagnostic",
        "note": (
            "Frontier-shaped hard tasks that this machine can actually run.  Screened first as a "
            "baseline with no adapter: what bare scores here says whether the search should stay "
            "in bench/ at all.\n"
            "\n"
            "lean4-proof is deliberately absent.  It is the one task on this machine that is "
            "genuinely frontier-shaped -- a real theorem proof -- but lean, lake and elan are all "
            "missing, and without a type checker there is no verdict to read, so it cannot be "
            "partially ported."
        ),
        "source": "bench/external/terminal-bench-1 (Terminal-Bench 2.0, arXiv 2601.11868)",
        "max_tokens": 24000,
        "reasoning_effort": "max",
        # Sized for BOTH legs: 60993a4b showed an undersized ceiling drops cases silently.
        "budget": {"max_total_tokens": 300000},
        "groups": [{
            "id": "frontier_hard",
            "defaults": {
                "driver": {"id": "workspace", "version": "1"},
                "graders": [{"id": "workspace_tests"}],
            },
            "cases": cases,
        }],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for case in cases:
        files = sorted(case["input"]["files"])
        gap = "GAP" if case["deps_note"].startswith("GAP") else "ok"
        raised = case_id in PER_CASE_MAX_TOKENS
        print(f"  {case['id']:<22} tb_task={case['tb_task']:<28} "
              f"task={len(case['input']['task']):<5} fixtures={files or '(none)'} "
              f"steps={case['input']['max_steps']} max_tokens={case['max_tokens']}"
              f"{' (raised: hit the wall)' if raised else ''} env={gap}")


if __name__ == "__main__":
    main()