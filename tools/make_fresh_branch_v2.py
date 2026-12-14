"""Same three cases, grader changed from legacy contains (strict final answer) to final_line.

Measured cause: temporal_sequence-0 produced "\\boxed{60, 1}" against oracle "60, 1" and failed
because trials_runner gates 'contains' through research.strict_answer, which demands a strict final
answer form. final_line compares the last answer line, so it measures the reasoning, not the wrapper.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
want = ['web_of_lies-0', 'sarc_triples-0', 'temporal_sequence-0']
manifest = {
    "name": "fresh-branch-short-three-final-line",
    "promotion": "diagnostic",
    "note": "Identical cases and oracles as fresh-branch-short-three; only the grader changes to final_line because strict final answer formatting, not reasoning, caused the temporal_sequence failure.",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 4096,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 12000},
    "groups": [{
        "id": "fresh_short_fl",
        "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "final_line"}]},
        "cases": [{"id": k, "held_out": False, "input": {"prompt": cases[k]['input']},
                   "oracle": {"answer": cases[k]['target']}, "max_tokens": 4096} for k in want],
    }],
}
out = ROOT / 'trials/manifests/fresh-branch-short-three-final-line.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size)