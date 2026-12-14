"""Compare the .lean files an episode left in its workspace against the task's originals.

Why this check exists. The oracle asserts theorem statements are UNCHANGED (test_theorem_statements_
unchanged compares normalised text against EXPECTED_THEOREMS), and trial 4c37bcc4637aae7c84950a51 graded
that case as passing while tools/repro-lean4-grader.py reproduced five failures on the same workspace. One
of two things must be true: either the episode edited a statement, or the reconstruction is lossy. This
script separates them before anyone touches the fixture.

It also reports WHY `python -c` stopped being usable for this: four multi-line attempts through the
PowerShell console printed nothing at all -- no output, no error -- so the check lives in a file where it
can be re-run and trusted.

Usage:  python tools/diff-lean4-artifact.py [TRIAL_DIR ...]
"""

from __future__ import annotations

import ast
import difflib
import json
import re
import sys
from pathlib import Path

def expected_theorems() -> dict:
    """Pull EXPECTED_THEOREMS out of the oracle and evaluate it as a literal.

    Needed because the episode left all three .lean files byte-identical to the task's own originals,
    so a failing statement check cannot be the model's doing -- it has to be the oracle disagreeing with
    its own data. That distinction is only visible by running the same normalisation the test runs.
    """
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cases = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        cases.extend(group.get("cases") or [])
    code = cases[0]["oracle"]["tests_code"]
    match = re.search(r"(?ms)^EXPECTED_THEOREMS\s*=\s*(\{.*?^\})", code)
    if not match:
        return {}
    try:
        return ast.literal_eval(match.group(1))
    except (ValueError, SyntaxError) as exc:
        print(f"  could not evaluate EXPECTED_THEOREMS: {exc}")
        return {}

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DATA = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "lean4-proof" / "data"
DEFAULT_TRIAL = "4c37bcc4637aae7c84950a51"
MANIFEST = ROOT / "trials" / "manifests" / "lean4-proof.json"


def main() -> int:
    trial_ids = sys.argv[1:] or [DEFAULT_TRIAL]
    problems = 0

    for trial_id in trial_ids:
        artifact = ROOT / "trials" / trial_id / "tb-lean4-proof.base.json"
        if not artifact.is_file():
            print(f"FAIL  no artifact at {artifact}")
            problems += 1
            continue

        data = json.loads(artifact.read_text(encoding="utf-8"))
        files = data.get("files") or {}
        print(f"--- {trial_id}: {len(files)} file(s) in the snapshot ---")

        for name in ("p1.lean", "p2.lean", "p3.lean"):
            got = files.get(f"data/{name}")
            original = SOURCE_DATA / name
            want = original.read_text(encoding="utf-8") if original.is_file() else None
            if got is None:
                print(f"  {name:<9} ABSENT from the snapshot")
                problems += 1
                continue
            if want is None:
                print(f"  {name:<9} no original on disk to compare against")
                continue
            identical = got.strip() == want.strip()
            print(f"  {name:<9} identical={identical}  artifact={len(got)} chars  "
                  f"original={len(want)} chars  sorry={got.count('sorry')}")
            if not identical:
                diff = list(difflib.unified_diff(want.splitlines(), got.splitlines(),
                                                 "original", "artifact", lineterm=""))
                for line in diff[:14]:
                    print(f"      {line}")

        # Now replay the oracle's own statement check against the shipped text.
        expected = expected_theorems()
        normalised = {n: " ".join((files.get(f"data/{n}") or "").split()) for n in expected}
        for filename, config in sorted(expected.items()):
            names = config.get("theorem_names") or []
            sigs = config.get("signatures") or []
            for theorem_name, signature in zip(names, sigs):
                decl = " ".join(signature.split(" := by")[0].split())
                present = decl in normalised.get(filename, "")
                print(f"  oracle statement {filename}::{theorem_name} -> "
                      f"{'found' if present else 'NOT FOUND IN SHIPPED FILE'}")
                if not present:
                    problems += 1
                    print(f"      expected: {decl[:110]}")
    print(f"PROBLEMS: {problems}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
