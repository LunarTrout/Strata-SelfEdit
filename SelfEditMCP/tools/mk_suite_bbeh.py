"""Build a broad BBEH suite from the upstream task files (google-deepmind/bbeh).

For every BBEH task pick the case with the longest input (empirically the hardest under a
fixed budget: more objects to track, longer traces to audit), then freeze input/target
byte-identically so the per-case base cache stays valid across every future candidate.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "bench" / "raw" / "bbeh"
RAW.mkdir(parents=True, exist_ok=True)

TASKS = """bbeh_boardgame_qa bbeh_boolean_expressions bbeh_buggy_tables bbeh_causal_understanding
bbeh_disambiguation_qa bbeh_dyck_languages bbeh_geometric_shapes bbeh_hyperbaton bbeh_linguini
bbeh_movie_recommendation bbeh_multistep_arithmetic bbeh_nycc bbeh_object_counting
bbeh_object_properties bbeh_sarc_triples bbeh_shuffled_objects bbeh_spatial_reasoning
bbeh_sportqa bbeh_temporal_sequence bbeh_time_arithmetic bbeh_web_of_lies bbeh_word_sorting
bbeh_zebra_puzzles""".split()

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 8192
PER_TASK = int(sys.argv[2]) if len(sys.argv) > 2 else 1
OUT = sys.argv[3] if len(sys.argv) > 3 else "bbeh23"
# rank 0 = longest input, 1 = second longest, ... : a held-out suite for the same task family
RANK = int(sys.argv[4]) if len(sys.argv) > 4 else 0


def fetch(task: str) -> Path:
    dest = RAW / f"{task}.json"
    if dest.is_file() and dest.stat().st_size > 1000:
        return dest
    url = (f"https://raw.githubusercontent.com/google-deepmind/bbeh/main/"
           f"bbeh/benchmark_tasks/{task}/task.json")
    subprocess.run(["curl", "-sS", "-m", "90", "-L", "-o", str(dest), url], check=True)
    return dest


cases = []
for task in TASKS:
    path = fetch(task)
    data = json.loads(path.read_text(encoding="utf-8"))
    examples = data.get("examples") or []
    if not examples:
        print(f"  !! {task}: no examples", flush=True)
        continue
    ranked = sorted(examples, key=lambda ex: len(ex.get("input", "")), reverse=True)[RANK:RANK + PER_TASK]
    for i, ex in enumerate(ranked):
        suffix = str(RANK + i) if RANK else str(i)
        cases.append({"id": f"{task.replace('bbeh_', '')}-{suffix}", "task": task,
                      "input": ex["input"], "target": ex["target"], "max_tokens": BUDGET})
    print(f"  {task:32s} examples={len(examples):4d} picked input_len={len(ranked[0]['input']):6d} "
          f"target={str(ranked[0]['target'])[:24]!r}", flush=True)

suite = {"name": OUT, "note": f"upstream BBEH, rank{RANK} (by input length) case per task, max_tokens={BUDGET}, "
                             f"cases frozen for cache-stable paired trials", "cases": cases}
dest = ROOT / "bench" / (OUT + ".json")
dest.write_text(json.dumps(suite, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {dest} cases={len(cases)} budget={BUDGET}")
