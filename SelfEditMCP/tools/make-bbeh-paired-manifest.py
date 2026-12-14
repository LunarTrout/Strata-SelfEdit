"""Build the cheap paired package EVALUATION.md asks for after the overnight session.

The new rule is explicit: "Перепроверь старого лидера дешёвым парным пакетом. Скрининг BBEH-23
для 1121f762… дал 0 побед и 4 поражения. Начни с двух уже обнаруженных регрессий,
boolean_expressions-0 и dyck_languages-0, с официальным зачётом и подтверждёнными
параметрами."  And: "Старые отчёты quick_eval используй как подсказки для выбора кейса.
Его кэш и текстовый зачёт требуют повторного подтверждения в парном раннере."

So the quick_eval screens that found the regressions are HINTS.  This manifest is the
re-confirmation, and it goes through submit_trial rather than quick_eval.

Three cases, not two:

  boolean_expressions-0  regression under the leader, oracle (A)
  dyck_languages-0       regression under the leader, oracle 11
  linguini-0             the one win CAA-L23 produced, oracle talàm

linguini-0 is included because it is the only case in the session where a measured direction
fixed a near-miss the finger-picked one did not, and because a package that re-confirms the
regressions but says nothing about the win leaves the next decision half-informed.

Budget is the OFFICIAL bbeh23 one, 8192, not the 4096 that cand-settle-l23.json used.  The
rule asks for "подтверждёнными параметрами", and the published suite's own ceiling is 8192;
comparing against published numbers requires matching protocols.

Usage:  python tools/make-bbeh-paired-manifest.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh23.json"
OUT = ROOT / "trials" / "manifests" / "bbeh-paired-regressions.json"

# (case id, held_out, why it is in the package)
PICKS = [
    ("boolean_expressions-0", False,
     "regression under leader 1121f762: base answered (A), candidate answered B"),
    ("dyck_languages-0", False,
     "regression under leader 1121f762: base answered 11, candidate answered 25"),
    ("linguini-0", True,
     "the one win CAA-L23 produced: base answered talam, candidate answered talàm, "
     "exactly the target.  Held out because the editor has not seen it as a regression."),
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
        "name": "bbeh-paired-regressions",
        "promotion": "capability",
        "note": (
            "Cheap paired package for the leader, per EVALUATION.md 'Как продолжить после "
            "ночной сессии 10–11 декабря', step 1.  The quick_eval screens that found these "
            "regressions are hints; this is the re-confirmation, and it runs through "
            "submit_trial because the rule says a quick_eval cache and text grading need "
            "re-confirmation in the paired runner.\n"
            "\n"
            "Budget is the official bbeh23 ceiling, 8192, not the 4096 that "
            "trials/manifests/cand-settle-l23.json used, because the rule asks for confirmed "
            "parameters and comparison against published numbers requires matching protocols.\n"
            "\n"
            "linguini-0 is held_out.  It is the only case in the session where a measured "
            "direction (CAA-L23, 91a9e857) fixed a near-miss the finger-picked leader did not: "
            "the base answered 'talam' and the candidate answered 'talàm', exactly the target. "
            "Keeping it held out means a promotion cannot rest on a case the edit was built "
            "against."
        ),
        "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
        "max_tokens": OFFICIAL_MAX_TOKENS,
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 120000},
        "groups": [{
            "id": "bbeh_paired",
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
        # 'talàm', whose à has no cp1251 mapping, so a plain repr raised UnicodeEncodeError
        # after the manifest had already been written.
        print(f"  {case['id']:<24} oracle={ascii(case['oracle']['answer']):<12} "
              f"max_tokens={case['max_tokens']:<6} held_out={case['held_out']}")


if __name__ == "__main__":
    main()