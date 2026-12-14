"""Control for the lean4-proof fixture: does the shipped Lake project actually avoid the clone?

Why this file exists rather than an inline `python -c`. Three measurements were lost to the console
this session because multiline or nested-quote Python printed nothing or died on a syntax error --
including the negative control below, which had to move into a file to run at all. A check that
silently does not execute is not a check.

What it checks, and why each item is on the list:

1. NO UTF-8 BOM. Lake's TOML parser rejects a leading EF BB BF with "expected end of input" at
   lakefile.toml:1:0. Two failed `lake build` attempts here were caused by exactly that, written by
   Set-Content -Encoding UTF8. Python's write adds no BOM, but the assertion pins the property
   instead of assuming it.
2. PATH REQUIRE, NOT SCOPE REQUIRE. A scope require clones Mathlib with git inside EVERY episode;
   trial c5e27fc51e958b8947aa2bee spent all 30 steps on that and wrote zero proofs.
3. THE PATH RESOLVES. A path require to a missing directory is a worse failure than the clone it
   replaced, because it fails late and obscurely.
4. PROOFS SHIPPED VERBATIM WITH THEIR sorries. If a theorem went missing the case would measure less
   and still report a verdict.

Usage:  python tools/test-lean4-fixture.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "trials" / "manifests" / "lean4-proof.json"
BOM = chr(0xFEFF)
LAKEFILE_KEY = "lean_project/lakefile.toml"


def shipped_files(manifest: dict) -> dict:
    """Find the case's input.files under either manifest shape (cases or groups)."""
    cases = list(manifest.get("cases") or [])
    for group in manifest.get("groups") or []:
        cases.extend(group.get("cases") or [])
    if not cases:
        raise SystemExit("no cases found in the manifest -- nothing to check")
    return cases[0]["input"]["files"]


def check(files: dict) -> list[str]:
    """Return every reason this fixture set would mislead. Empty means it is sound."""
    failures: list[str] = []

    for name, body in sorted(files.items()):
        if body.startswith(BOM):
            failures.append(f"BOM at the start of {name}; Lake's TOML parser stops at 1:0")

    lakefile = files.get(LAKEFILE_KEY)
    if lakefile is None:
        failures.append("no lean_project/lakefile.toml fixture")
    else:
        # Scan for ANY scope require, not just the shipped value. The selfcheck caught this: after
        # mutating path -> scope the line reads scope = "C:/...mathlib", so matching the literal
        # leanprover-community string reported the WRONG reason and the selfcheck flagged it MISSED.
        scope_lines = [ln.strip() for ln in lakefile.splitlines()
                       if ln.strip().startswith("scope")]
        if scope_lines:
            failures.append(f"lakefile still has a SCOPE require ({scope_lines[0]}) "
                            "-- episodes would clone Mathlib")
        if "path =" not in lakefile:
            failures.append("lakefile has no PATH require -- use_built_mathlib did not fire")
        for line in lakefile.splitlines():
            line = line.strip()
            if line.startswith("path ="):
                target = line.split("=", 1)[1].strip().strip('"')
                if not Path(target).is_dir():
                    failures.append(f"path require points at a missing directory: {target}")

    for name, expected in (("p1.lean", 3), ("p2.lean", 3), ("p3.lean", 2)):
        body = files.get(f"data/{name}")
        if body is None:
            failures.append(f"data/{name} missing from the fixtures")
            continue
        found = body.count("sorry")
        if found != expected:
            failures.append(f"data/{name} carries {found} sorry, expected {expected}")

    return failures


def selfcheck(files: dict) -> int:
    """Break the fixture on purpose and require check() to notice each break."""
    good = files.get(LAKEFILE_KEY, "")
    variants = [
        ("BOM prefix", dict(files, **{LAKEFILE_KEY: BOM + good}), "bom"),
        ("scope require",
         dict(files, **{LAKEFILE_KEY: good.replace("path =", "scope =")}), "scope"),
        ("no path require",
         dict(files, **{LAKEFILE_KEY: good.replace("path =", "name =")}), "no path"),
        ("missing theorem", {k: v for k, v in files.items() if not k.endswith("p2.lean")},
         "data/p2.lean"),
    ]
    misses = 0
    for label, mutated, needle in variants:
        found = check(mutated)
        hit = any(needle in f.lower() for f in found)
        print(f"{'ok   ' if hit else 'FAIL '} selfcheck: {label} -> "
              f"{'detected' if hit else 'MISSED'} ({len(found)} failure(s))")
        misses += 0 if hit else 1
    return misses


def main() -> int:
    if not MANIFEST.is_file():
        print(f"FAIL  {MANIFEST} does not exist; run make-lean4-proof-manifest.py first")
        return 1

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = shipped_files(manifest)

    for line in files.get(LAKEFILE_KEY, "").splitlines():
        if line.strip().startswith("path ="):
            target = Path(line.split("=", 1)[1].strip().strip('"'))
            verdict = "resolves" if target.is_dir() else "is missing"
            print(f"ok    path require {verdict} -> {target}")

    failures = check(files)
    n_cases = len(manifest.get("cases") or []) + len(manifest.get("groups") or [])
    print(f"ok    {len(files)} fixtures shipped, {n_cases} case(s)")
    for failure in failures:
        print(f"FAIL  {failure}")

    missed = selfcheck(files)
    print(f"FAILURES: {len(failures) + missed}")
    return 1 if (failures or missed) else 0


if __name__ == "__main__":
    sys.exit(main())
