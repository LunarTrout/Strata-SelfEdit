"""Print selected test bodies out of a manifest's oracle, so assertions can be read, not guessed.

Why this is a file. Three inline attempts today died on the same console quirk: `python -c @"..."@`
through PowerShell 5.1 prints NOTHING at all -- no error, no output -- which once cost a whole
measurement before it was noticed. A script is durable and re-runnable; a one-liner is not.

Usage:  python tools/show-lean4-tests.py [NAME ...]
        (no arguments prints every test function in the case's oracle)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "trials" / "manifests" / "lean4-proof.json"


def tests_code() -> str:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cases = list(data.get("cases") or [])
    for group in data.get("groups") or []:
        cases.extend(group.get("cases") or [])
    if not cases:
        raise SystemExit("manifest has no cases")
    return cases[0]["oracle"]["tests_code"]


def main() -> int:
    code = tests_code()
    lines = code.splitlines()
    defs = [(i, lines[i].strip()) for i, l in enumerate(lines) if l.startswith("def ")]
    if not defs:
        print("no test functions found -- is the oracle a pytest file?")
        return 1

    wanted = [w.lower() for w in sys.argv[1:]]
    print(f"{len(defs)} test function(s) in {MANIFEST.name}")
    for index, (start, signature) in enumerate(defs):
        end = defs[index + 1][0] if index + 1 < len(defs) else len(lines)
        body = lines[start:end]
        if wanted and not any(w in signature.lower() for w in wanted):
            continue
        print("=" * 74)
        print(chr(10).join(body).rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
