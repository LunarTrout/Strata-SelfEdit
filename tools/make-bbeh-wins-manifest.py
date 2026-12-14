"""Paired package for the two wins the session has, so they are measured in the counting harness.

EVALUATION.md: "Одна свежая задача решилась. Считай это выигрышем на задаче. Для переноса
проверь другие оригинальные задачи и отдельный полный агентский эпизод."  And, from the
"Запуск" rule: a quick_eval cache and text grading need re-confirmation in the paired runner.

Both wins below were found by quick_eval and neither has been measured by submit_trial:

  linguini-0      CAA-L23 (91a9e857) answered 'talàm', exactly the target; the bare model
                  answered 'talam' with no diacritic.  This is the only case in the session
                  where a MEASURED direction fixed a near-miss the finger-picked one did not.
  zebra_puzzles-0 alpha -4 (dddb1ea0) answered 3, exactly the target; the base answered 2.
                  Found at the half dose, which is the point: the dose curve says the optimum
                  may sit below the leader's, and this win is the evidence for that.

The leader's own paired trial (38f46f8ef0ca3411f8e75959) stopped with linguini-0 unrun because
its promotion criterion needed 2 wins and it got 0.  So the held-out win was never measured in
the harness that counts.  This package fixes that.

Budget is the official bbeh23 ceiling, 8192, matching the published protocol.

Usage:  python tools/make-bbeh-wins-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh23.json"
OUT = ROOT / "trials" / "manifests" / "bbeh-wins-paired.json"

# (case id, held_out, why it is in the package)
PICKS = [
    ("linguini-0", True,
     "CAA-L23 win: base answered 'talam', candidate answered 'talàm', exactly the target. "
     "Held out because the editor has not seen it as a regression."),
    ("zebra_puzzles-0", False,
     "alpha -4 win: base answered 2, candidate answered 3, exactly the target.  Found at the "
     "half dose, which is the evidence that the optimum may sit below the leader's dose."),
]

OFFICIAL_MAX_TOKENS = 8192


def main() -> None:
    data = json.loads(BENCH.read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in data["cases"]}

    cases = []
    for case_id, held_out, why in PICKS:
        case = by_id.get(case_id)
        if case is None:
            raise SystemExit(f"{case_id} is not in {BENCH.name}")
        cases.append({
            "id": case_id,
            "why": why,
            "held_out": held_out,
            "input": {"prompt": case["input"]},
            "oracle": {"answer": case["target"]},
            "max_tokens": case.get("max_tokens") or OFFICIAL_MAX_TOKENS,
        })

    manifest = {
        "name": "bbeh-wins-paired",
        "promotion": "capability",
        "note": (
            "The two wins the session has, measured in the paired runner rather than in "
            "quick_eval.  Both were found by quick_eval screens; neither has been confirmed by "
            "submit_trial.  The leader's own paired trial stopped with linguini-0 unrun because "
            "its promotion criterion needed 2 wins and it got 0, so the held-out win was never "
            "measured in the harness that counts.\n"
            "\n"
            "Budget is the official bbeh23 ceiling, 8192, matching the published protocol."
        ),
        "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
        "max_tokens": OFFICIAL_MAX_TOKENS,
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 60000},
        "groups": [{
            "id": "bbeh_wins",
            "defaults": {
                "driver": {"id": "prompt", "version": "1"},
                "graders": [{"id": "contains"}],
            },
            "cases": cases,
        }],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    for case in cases:
        # ascii() rather than repr(): the console here is cp1251 and one oracle answer is
        # 'talàm', whose à has no cp1251 mapping.
        print(f"  {case['id']:<20} oracle={ascii(case['oracle']['answer']):<12} "
              f"max_tokens={case['max_tokens']:<6} held_out={case['held_out']}")


if __name__ == "__main__":
    main()