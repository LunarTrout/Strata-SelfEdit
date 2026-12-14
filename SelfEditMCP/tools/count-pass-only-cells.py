"""How much of the passing inventory rests on `pass` alone?

Why this question exists. `_grader_argv` (trial a61c63c9) revealed that workspace_tests had been running
pytest-style oracles with an interpreter that calls no tests: exit 0, empty output, passed True. Five
cached legs were re-graded for 1.866 s and every pass became a fail. Verdicts recorded BEFORE that fix are
therefore suspect in exactly the cells where `pass` is the only evidence -- a later re-grade would have
moved them.

So: read trials/passes-inventory.json, and for each passing cell report whether it also holds a win or tie.
A cell whose only support is `pass` is the set still exposed to the pre-fix grading, and that count is
what this prints. A cell with a win or tie is corroborated by the paired runner and does not depend on the
old grader's semantics at all.

Usage:  python tools/count-pass-only-cells.py
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "trials" / "passes-inventory.json"


def load():
    """Return (case, adapter_label, passed, total, mix) for every cell.

    The accepted form is mirrored from passes-inventory.py rather than guessed: the file maps case -> list
    of cells, and each cell is a POSITIONAL list [adapter_label, passed, total, verdict_mix]. An earlier
    draft here assumed a 'cells' key of objects and died on len(None); that is what this docstring records.
    """
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    rows = []
    for case, cells in data.items():
        for cell in cells:
            label, passed, total, mix = (cell + [None, 0, 0, {}])[:4]
            rows.append((case, str(label), int(passed or 0), int(total or 0), dict(mix or {})))
    return rows


def main() -> None:
    rows = load()
    pass_only, corroborated = [], []
    for case, label, passed, total_n, mix in rows:
        if not passed:
            continue
        # A win/tie comes from the paired runner and cannot be a vacuous grader artefact.
        if any(verdict in ("win", "tie") for verdict in mix):
            corroborated.append((case, label, passed, total_n, mix))
        else:
            pass_only.append((case, label, passed, total_n, mix))

    print(f"cells in inventory : {len(rows)}   passing cells: {len(pass_only) + len(corroborated)}")
    print(f"  corroborated by a win/tie          : {len(corroborated)}")
    print(f"  on `pass` alone (pre-fix exposure) : {len(pass_only)}")
    print()
    print("the exposed cells -- each rests on grading that predates _grader_argv:")
    for case, label, passed, total_n, mix in sorted(pass_only):
        print(f"  {case:<34} {label:<28} {passed}/{total_n}  {mix}")


if __name__ == "__main__":
    main()
