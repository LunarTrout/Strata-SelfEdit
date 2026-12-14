"""Emit the lean4-proof case: the one task on this machine that is frontier-shaped, not merely hard.

Why it could not run before and can now.  lean4-proof gives three theorem statements with `sorry` in
place of the proof and grades by running `lake env lean` on each file from a Lake project.  That
needs Lean, Lake and Mathlib, and all three were missing: lean, lake and elan were absent, and when
elan was installed `lake new` still died on "error: failed to execute 'git': no such file or
directory" -- not because git is missing (C:\\Users\\epicc\\bin\\git.cmd forwards to a working
git 2.56.0.windows.4) but because lake spawns git WITHOUT a shell and exec-style lookup does not
consider .cmd.  Putting the git directory itself on PATH cleared it.

What is shipped as fixtures, and why.  The three theorem files are copied verbatim from the task's
data/ directory so provenance holds: p1.lean states sum_cubes, p2.lean choose_sq_sum, p3.lean
p3_left and p3_right.  lakefile.toml and lean-toolchain are shipped too, so the episode spends its
steps writing proofs rather than authoring configuration -- this session has already measured that
interface friction eats turns (seven of thirteen steps lost to unparsed replies before _first_xml;
ten of twenty to 'write_file needs args.content' before the flat shape was accepted).

What is deliberately NOT shipped.  The built Mathlib.  `lake build` took 779.9 s and downloaded
1891 files here, and its .olean outputs are binary rather than text, so input.files cannot carry
them.  The episode therefore builds inside itself, which means this first run also measures
toolchain handling.  That is recorded in the note instead of being hidden.

One discrepancy worth stating: the `math` template pins leanprover/lean4:v4.37.0-rc2 while the task
asks for v4.21.0, so BOTH toolchains are now installed under %USERPROFILE%\\.elan\\toolchains and
the shipped lean-toolchain says which one the grader uses.

Usage:  python tools/make-lean4-proof-manifest.py
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASK = (ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "lean4-proof")
OUT = ROOT / "trials" / "manifests" / "lean4-proof.json"

PROJ = Path(r"C:\Users\epicc\Desktop\StrataPortable\lean\lean_proj")

# Where the already-built Mathlib lives, so an episode can point at it instead of cloning it.
MATHLIB = os.environ.get(
    "STRATA_LEAN4_MATHLIB",
    str(PROJ / ".lake" / "packages" / "mathlib"),
)


def use_built_mathlib(text: str) -> str:
    """Turn the shipped scope require into a PATH require.

    A `scope = "leanprover-community"` require makes Lake clone Mathlib with git inside EVERY
    episode. Trial c5e27fc51e958b8947aa2bee measured that cost: its base leg spent all 30 steps on
    tool calls, ended up holding a full mathlib git checkout under lean_project/.lake/packages/
    mathlib, and left both proofs untouched (p1 sorry=3, p2 sorry=3, p3 sorry=2). Pointing the
    require at the already-built package removes the clone entirely.

    This changes the test, so it is recorded as one rather than passed off as an improvement: the
    official task asks the model to install Lean and Mathlib, and here that cost is paid once,
    outside the episode, so the steps can go to proofs. Verified on CPU -- `lake build` with a path
    require reported "Completed successfully in 20925 ms" against 779.9 s for the git-clone version,
    and exit 0 both times, so the difference is setup work, not capability.

    One trap paid for here as well: Lake's TOML parser rejects a file starting with a UTF-8 BOM,
    failing with "expected end of input" at lakefile.toml:1:0. PowerShell 5.1's Set-Content
    -Encoding UTF8 writes that BOM silently (bytes EF BB BF), while Python's write does not -- so the
    generated fixture is safe, but any hand-edited lakefile.toml on this machine must be checked for
    a leading EF BB BF before its errors are believed.
    """
    target = 'path = "%s"' % MATHLIB.replace("\\", "/")
    replaced = re.sub(r'(?m)^scope = "leanprover-community"\s*$', target, text)
    return replaced if replaced != text else text

# Steps per episode.  Env-overridable so a repeat can test another value without editing code.
#
# Justified by measurement, not preference.  Trial c5e27fc51e958b8947aa2bee's base leg used ALL 30
# steps on tool calls -- its last six observations are run_shell exit codes alternating 1/0/1/0/0/1
# -- and its final workspace holds a FULL mathlib git checkout under lean_project/.lake/packages/
# mathlib, i.e. the episode clones Mathlib inside itself.  Both proofs stayed untouched (p1 sorry=3,
# p2 sorry=3, p3 sorry=2), so not one step reached a theorem.
#
# Raising the shell timeout to 240 s cut timeouts from two per episode to one and changed nothing
# else.  That localises the wall: it is steps spent on setup, not command duration.  So 48 buys
# headroom over the measured 30 without claiming sufficiency -- and if the extra steps go to more
# cloning rather than proofs, the honest next move is to ship a pre-built Mathlib into the workspace
# instead of keeping raising this number.


def de_app(text: str) -> str:
    """Rewrite /app/... to a workspace-relative path.

    Same reasoning as make-tb-manifest.py: Terminal-Bench addresses files under /app, the Docker
    WORKDIR, while workspace_driver runs tests with cwd at the episode's workspace root.  Baseline
    689c5f9eb74b59aa54307c01 died on tb-huarong-dao for exactly this reason.
    """
    return text.replace("/app/", "")


def force_utf8_reads(text: str) -> str:
    """Give the oracle's file reads an explicit encoding.

    Found by reproduction, not by reading. Reproducing trial 4c37bcc4637aae7c84950a51 by hand failed
    test_theorem_statements_unchanged with "Theorem statement for sum_cubes in p1.lean has been
    modified", yet tools/diff-lean4-artifact.py -- which reads the same file as UTF-8 -- finds all four
    declarations present. The difference is that this machine's preferred encoding is cp1251 and the
    oracle opens its data files with a bare open(f"data/{filename}", 'r'), three times. So UTF-8 bytes
    were decoded as cp1251, and the theorem statements it compares against -- which contain N,
    the big-sum operator and the element-of symbol -- could not match the test's own expected strings.

    The oracle was failing on ITS OWN DATA. Per EVALUATION.md that is a test to fix rather than a model
    to blame, and it belongs to the same family as de_app(): a portability adaptation of an official
    task, recorded as such instead of being presented as an improvement to the model.
    """
    pattern = r"""open\(f"data/\{filename\}", 'r'\)"""
    return re.sub(pattern, 'open(f"data/{filename}", \'r\', encoding="utf-8")', text)


def de_app_tests(text: str) -> str:
    """Rewrite the QUOTED /app/ paths inside tests_code, exactly as make-tb-manifest.py does.

    test_outputs.py addresses everything absolutely -- Path('/app/data'), open(f'/app/data/{f}'),
    cwd='/app/lean_project', subprocess cwd='/app'.  On this machine there is no /app, so
    get_lean_files() returns an EMPTY list and every file-level test then loops over nothing:
    test_proofs_complete_no_sorry, test_proofs_compile_without_warnings and
    test_no_prohibited_tactics all pass vacuously.  That is why trial 1155afb491207fe2f3f6b43b
    reported PASS on a workspace whose three proofs still contain seven 'sorry' mentions and not one
    omega/ring/decide tactic -- the oracle was checking nothing, not the model failing.  EVALUATION.md
    puts the oracle first for exactly this reason.

    Quoted occurrences of '/app/...' are rewritten, so f'/app/data/{filename}' becomes
    f'data/{filename}'.

    A second pass catches the one occurrence WITHOUT a trailing slash: test_lean_environment_setup
    runs subprocess.run(['lean', '--version'], cwd='/app').  Replacing only '/app/' leaves that bare
    /app in place and the test would still look for a directory this machine does not have, so it is
    mapped to '.' -- the workspace root, which is where the driver already runs tests.

    The pairs are built from chr(34)/chr(39) rather than nested quotes: the obvious one-liner with
    four nested quote characters in it is a syntax error waiting to happen, and it was.
    """
    dq, sq = chr(34), chr(39)
    for old, new in ((dq + "/app/", dq), (sq + "/app/", sq),
                     (dq + "/app" + dq, dq + "." + dq), (sq + "/app" + sq, sq + "." + sq)):
        text = text.replace(old, new)
    return text


def block_instruction(text: str) -> str:
    """Read the `instruction:` block scalar out of task.yaml.

    Two YAML details bit here and both are worth writing down.  First, the value is a BLOCK scalar,
    so matching only to end of line captures the indicator character and nothing else -- an earlier
    version reported every instruction as 2 characters.  Second, this particular file writes
    `instruction: |-`, a STRIP-CHOMP indicator: the regex must accept the trailing `-` (and `+`),
    not just `|`, or it never matches at all and the instruction comes out empty.

    The block runs until the next top-level key at column zero; the body's own lines are indented, so
    that anchor is unambiguous.  It is dedented by the block's minimum indent afterwards.
    """
    match = re.search(r"(?m)^instruction:[ \t]*([^\n]*)$", text)
    if not match:
        return ""
    rest = match.group(1).strip()
    if rest and rest[0] not in "|>":
        return rest                      # a short scalar, no block to read
    tail = text[match.end():]
    stop = re.search(r"(?m)^[A-Za-z_][A-Za-z0-9_]*:", tail)
    block = tail[:stop.start()] if stop else tail
    lines = block.split("\n")
    indents = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
    base = min(indents) if indents else 0
    return "\n".join(line[base:] if line.strip() else "" for line in lines).strip()


def main() -> None:
    task_yaml = (TASK / "task.yaml").read_text(encoding="utf-8")
    instruction = de_app(block_instruction(task_yaml))
    tests_code = force_utf8_reads(de_app_tests((TASK / "tests" / "test_outputs.py")
                                               .read_text(encoding="utf-8")))

    files = {}
    for name in ("p1.lean", "p2.lean", "p3.lean"):
        source = TASK / "data" / name
        files[f"data/{name}"] = source.read_text(encoding="utf-8")

    # The Lake configuration ships with the case so the episode is not spent authoring it.
    for rel in ("lakefile.toml", "lean-toolchain"):
        source = PROJ / rel
        if source.is_file():
            body = source.read_text(encoding="utf-8")
            if rel == "lakefile.toml":
                body = use_built_mathlib(body)
            files[f"lean_project/{rel}"] = body

    manifest = {
        "name": "lean4-proof",
        # diagnostic, not capability: the capability criterion needs 2 wins and has blocked
        # packages twice with "criterion unreachable: 0 win(s), 1 case(s) left, need 2".
        "promotion": "diagnostic",
        "note": (
            "Three Lean 4 theorem statements given with `sorry` in place of the proof: sum_cubes, "
            "choose_sq_sum, p3_left/p3_right.  Graded by `lake env lean` on each file plus a check "
            "that no `sorry`, no warnings and no exact?/apply? remain.\n"
            "\n"
            "This is the frontier axis the rest of the session was not on.  BBEH is logic and word "
            "puzzles and the agent episodes are file manipulation; Artificial Analysis Xhigh puts "
            "this model's weakest scores at HLE-Diamond 11.1 per cent against Claude Fable 5.2 Max "
            "at 80.2, MLCR-AA 5.6, Terminal-Bench-Science 5.2 and CritPt v2 Hard 13.5.\n"
            "\n"
            "It became runnable only this turn: elan installed, Lean 4.21.0 fetched (1782 MB), and "
            "`lake new` unblocked once the git DIRECTORY went on PATH -- lake execs git without a "
            "shell and .cmd is invisible to it.  `lake build` then took 779.9 s for 1891 files.\n"
            "\n"
            "Built Mathlib is NOT shipped because its .olean outputs are binary and input.files "
            "carries text, so this first run measures toolchain handling as well as proofs."
        ),
        "source": ("bench/external/terminal-bench-1/original-tasks/lean4-proof "
                   "(Terminal-Bench 2.0, arXiv 2601.11868)"),
        "max_tokens": 40000,
        "reasoning_effort": "max",
        # Sized for BOTH legs plus headroom: 60993a4b showed an undersized ceiling drops cases
        # silently (status partial) instead of reporting an error.
        "budget": {"max_total_tokens": 420000},
        "groups": [{
            "id": "lean4",
            "defaults": {
                "driver": {"id": "workspace", "version": "1"},
                "graders": [{"id": "workspace_tests"}],
            },
            "cases": [{
                "id": "tb-lean4-proof",
                "tb_task": "lean4-proof",
                "tb_category": "mathematics",
                "tb_difficulty": "hard",
                "why": ("mathematics/hard in Terminal-Bench 2.0 -- a real theorem proof, graded by "
                        "the type checker rather than by string containment"),
                # held_out: no edit this session was tuned on it.
                "held_out": True,
                "deps_note": ("lake build runs inside the episode (779.9 s here); built Mathlib is "
                              "not shipped because .olean is binary and input.files carries text"),
                # fresh_replay belongs at the CASE level, not inside input: trials_runner.py L1002
                # reads case.get("fresh_replay") to decide whether to skip the cache.  Nesting it in
                # input made it invisible and trial 9965fb05c85e40ea77a73915 came back cached true /
                # base_reused 1 at elapsed_s 0.167 -- so the oracle fix was never exercised and the
                # repeat measured nothing.
                "fresh_replay": True,
                "input": {
                    "task": instruction,
                    "files": files,
                    "capture_checkpoints": True,
                    # Building Mathlib plus three proofs needs more turns than the 12-16 used on
                    # the other workspace cases; this one legitimately takes many.
                    "max_steps": int(os.environ.get("STRATA_LEAN4_MAX_STEPS", "48")),
                    "step_tokens": 8000,
                },
                "oracle": {"tests_code": tests_code},
            }],
        }],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    case = manifest["groups"][0]["cases"][0]
    # max_tokens lives at the TOP LEVEL of this manifest, not per case -- there is one case and it
    # inherits.  Reading case['max_tokens'] raised KeyError after the file was already written.
    print(f"  {case['id']}  category={case['tb_category']}/{case['tb_difficulty']}  "
          f"task={len(case['input']['task'])} chars  steps={case['input']['max_steps']}  "
          f"max_tokens={manifest.get('max_tokens')}  "
          f"budget={(manifest.get('budget') or {}).get('max_total_tokens')}")
    for rel in sorted(case["input"]["files"]):
        print(f"      fixture {rel:<34} {len(case['input']['files'][rel])} chars")


if __name__ == "__main__":
    main()