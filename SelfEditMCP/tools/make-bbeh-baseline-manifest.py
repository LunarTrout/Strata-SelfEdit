"""Emit a bare-checkpoint baseline over three BBEH cases, mirroring the accepted single-case form.

Why this exists. The lease gate rejected every pre-swap adapter ('adapter was built for another model file'),
so there is no candidate to judge anything against; what is missing is the REFERENCE the new IQ3_XXS
checkpoint will be measured with. This takes three cases verbatim from bench/bbeh23.json -- same prompts and
same graders as trials/manifests/bbeh-single-word_sorting-0.json, which is the shape the paired runner
accepts -- so nothing about the tasks is invented or reworded.

Three cases, not seven: bundles of one to three survive the lease flakiness recorded in this session, while
six-case packets died on URLError 10061. word_sorting-0 and web_of_lies-1 are included because both have
prior measurements under the old checkpoint, and boolean_expressions-0 as a case whose answer form is short
enough to grade reliably.

Usage:  python tools/make-bbeh-baseline-manifest.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "bench" / "bbeh23.json"
OUT = ROOT / "trials" / "manifests" / "bbeh-baseline-new-checkpoint.json"
# web_of_lies-1 lives in bbeh-hard.json, not here; the copy present in bbeh23.json is web_of_lies-0.
IDS = ("word_sorting-0", "web_of_lies-0", "boolean_expressions-0")


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    by_id = {case["id"]: case for case in data.get("cases") or []}
    missing = [case_id for case_id in IDS if case_id not in by_id]
    if missing:
        raise SystemExit(f"missing from bench/bbeh23.json: {missing}")

    cases = []
    for case_id in IDS:
        source_case = by_id[case_id]
        # Mirrored from trials/manifests/bbeh-single-word_sorting-0.json, the accepted shape: input.prompt,
        # oracle.answer, and max_tokens per case. The bench stores these flatly (task / input / target), so
        # the first draft read c['input']['prompt'] against a STRING and found nothing.
        cases.append({
            "id": case_id,
            "held_out": True,
            "input": {"prompt": source_case["input"]},
            "oracle": {"answer": source_case["target"]},
            "max_tokens": int(source_case.get("max_tokens") or 8192),
        })
        # trials_runner reads case.get("fresh_replay") at the CASE level (L1055), not inside input -- putting
        # it there made the flag invisible, so stability-rep3 returned base_reused 3 with zero tokens spent in
        # 0.022 s: rep2 filled the cache and rep3 read it back instead of observing anything new.
        if os.environ.get("STRATA_FORCE_FRESH"):
            cases[-1]["fresh_replay"] = True

    payload = {
        "name": "bbeh-baseline-new-checkpoint",
        "promotion": "diagnostic",
        "note": ("Bare reference for the IQ3_XXS checkpoint. Prompts and graders copied verbatim from "
                 "bench/bbeh23.json; no adapter, so this measures the parent alone."),
        "source": str(SOURCE.relative_to(ROOT)),
        "max_tokens": 8192,
        "reasoning_effort": "max",
        "budget": {"max_total_tokens": 40000},
        "groups": [{"id": "bbeh_baseline",
                    "defaults": {"driver": {"id": "prompt", "version": "1"},
                                 "graders": [{"id": "contains"}]},
                    "cases": cases}],
    }
    name = "bbeh-baseline-new-checkpoint"
    if "--out" in sys.argv:
        name = sys.argv[sys.argv.index("--out") + 1]
    OUT = ROOT / "trials" / "manifests" / f"{name}.json"
    payload["name"] = name
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"wrote {OUT}")
    for entry in cases:
        prompt = str((entry.get("input") or {}).get("prompt") or "")
        answer = (entry.get("oracle") or {}).get("answer")
        print(f"  {entry['id']:<24} prompt={len(prompt):>6} chars  max_tokens={entry['max_tokens']}  "
              f"answer={str(answer)[:40]!r}")


if __name__ == "__main__":
    main()
