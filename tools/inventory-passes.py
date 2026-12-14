"""Aggregate what this model actually passes, from finished trial artifacts only.

Why this exists rather than a hand-written table. The session accumulated 97 result files across BBEH,
Terminal-Bench, fail3, agent episodes, state transitions and lean4-proof, run under three adapters and
several budgets -- and every claim of the form "the model solves X" was made by reading one artifact at
a time. That is how b753ceb7's win looked real until a fresh denominator removed it, and how web_of_lies-1
earned a win against one harness, a tie against another and a loss against a third. An inventory has to be
computed from the artifacts, not recalled.

What counts as a pass, and why that matters here. A leg is recorded as PASSED only when its verdict says
so: `win` and `tie` both mean the candidate passed (they differ in whether bare also passed), `loss` means
the candidate failed while its parent passed, `both_failed` means neither did. So per case this script
reports pass-fraction under each adapter, which is the honest version of "what does it pass" -- n varies
per cell and small n is printed rather than hidden.

Families come from the trial's own `families` block where present, else from the manifest name, so an
invented taxonomy is not imposed on top of the harness.

Usage:  python tools/inventory-passes.py [--json OUT]
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIALS = ROOT / "trials"

PASSED_VERDICTS = ("win", "tie", "pass")

ADAPTER_NAMES = {
    None: "bare",
    "": "bare",
    "off": "bare",
    "1121f762396e8a28460b0e58": "rank-1 L23 (leader)",
    "c89b2192aec3427826e683e5": "rank-3 L23",
    "da7f87bd09e212e3a7aaee46": "CAA-L15",
}


def adapter_label(adapter_id) -> str:
    key = (adapter_id or "").strip() or None
    return ADAPTER_NAMES.get(key, key[:12] if key else "bare")


def iter_results():
    """Yield every finished trial found on disk.

    Two shapes coexist and the first draft only handled one. A submission-style result carries
    `pairs` -- a list whose entries hold base/candidate legs plus adapter_proof -- while some older
    artifacts carry `cases`. Requiring only `summary` silently produced six cells out of 115 results,
    which is how an inventory came out nearly empty before it came out wrong.
    """
    for path in sorted(TRIALS.rglob("result.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        # The guard has to admit `baseline` too: a baseline-only trial carries neither `pairs` nor
        # `cases`, so requiring one of them dropped all four Terminal-Bench frontier legs before the
        # harvest below ever saw them. That is why cells stayed at 118 after the first fix.
        if isinstance(data, dict) and (data.get("pairs") or data.get("cases")
                                       or data.get("baseline")):
            yield path, data


def tally(trials_dir: Path):
    """(case, adapter) -> {'pass': n, 'fail': n, 'verdicts': Counter}."""
    cells = defaultdict(lambda: {"pass": 0, "fail": 0, "verdicts": defaultdict(int)})
    for path, data in iter_results():
        trial_id = path.parent.name
        summary = data.get("summary") or {}
        adapter = adapter_label(summary.get("adapter"))
        # Baseline trials store their legs under `baseline`, not `pairs`. Omitting them left trial
        # 2022a7af0cda8e5236eb0542 contributing ZERO cells while its own artifacts record a real pass
        # for tb-dna-assembly, tb-feal-linear and tb-movie-helper -- so the inventory would have
        # misreported Terminal-Bench by leaving out exactly the frontier-shaped tasks.
        records = (list(data.get("pairs") or []) + list(data.get("cases") or [])
                   + list(data.get("baseline") or []))
        for record in records:
            case_id = record.get("case") or record.get("id") or record.get("pair")
            verdict = record.get("verdict")
            if verdict is None:
                # Derive it: a pair whose candidate leg passed counts as passed, unless the base
                # passed too (tie) or failed too (both_failed).
                cand = record.get("candidate")
                base = record.get("base")
                if isinstance(cand, dict) and "passed" in cand:
                    cp, bp = bool(cand.get("passed")), bool((base or {}).get("passed"))
                    verdict = ("tie" if cp and bp else "win" if cp
                               else "loss" if bp else "both_failed")
                elif isinstance(base, dict) and "passed" in base:
                    # A baseline leg has no counterpart, so its own outcome is the whole observation.
                    verdict = "pass" if base.get("passed") else "failed"
            if not case_id or not verdict:
                continue
            cell = cells[(case_id, adapter)]
            cell["verdicts"][verdict] += 1
            # PASSED_VERDICTS includes `pass`, the older contract's spelling of a pass. Omitting it
            # made pipe-cap and its peers read 0/2 while their own artifacts say pass:2 -- an
            # inventory that misreads its own history is worse than none.
            cell["pass" if verdict in PASSED_VERDICTS else "fail"] += 1
    return cells


def main() -> int:
    argv = sys.argv[1:]
    out_json = None
    if "--json" in argv:
        out_json = Path(argv[argv.index("--json") + 1])

    cells = tally(TRIALS)
    by_case = defaultdict(list)
    for (case, adapter), counts in sorted(cells.items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
        total = counts["pass"] + counts["fail"]
        by_case[case].append((adapter, counts["pass"], total, dict(counts["verdicts"])))

    print(f"{'case':<26} {'adapter':<22} {'passed/total':>13}  verdict mix")
    print("-" * 100)
    thin = 0
    for case, rows in by_case.items():
        for adapter, passed, total, mixes in rows:
            if total == 1:
                thin += 1
            mix = ", ".join(f"{k}:{v}" for k, v in sorted(mixes.items()))
            print(f"{str(case):<26} {adapter:<22} {str(passed)+'/'+str(total):>13}  {mix}")
        if len(rows) > 1:
            print()

    print("-" * 100)
    print(f"cells: {sum(len(v) for v in by_case.values())}   cases: {len(by_case)}   "
          f"single-observation cells (n=1): {thin}")

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        payload = {str(case): rows for case, rows in by_case.items()}
        out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
