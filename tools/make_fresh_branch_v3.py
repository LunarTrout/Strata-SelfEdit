"""v3: keep real-failure cases on final_line; make temporal_sequence graded format-independently.

Measured cause from the previous baseline details:
  web_of_lies-0        last line '<unknown, unknown, unknown>' vs 'no, yes, no'   (real failure)
  sarc_triples-0       last line '1,0,1'               vs '1,1,0'                (real failure)
  temporal_sequence-0  last line '$$\\boxed{60, 1}$$'  vs '60, 1'                (LaTeX wrapper only)
normalize_answer does not unwrap \\boxed, so the third case measured formatting, not reasoning.
A regex on the same tokens keeps the check strict while ignoring the wrapper.
"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
manifest = {
    "name": "fresh-branch-three-v3",
    "promotion": "diagnostic",
    "note": "web_of_lies-0 and sarc_triples-0 graded by final_line (real failures); temporal_sequence-0 graded by regex built from its verbatim target so the LaTeX wrapper stops masking reasoning quality.",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 4096,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 12000},
    "groups": [{
        "id": "fresh_v3",
        "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "final_line"}]},
        "cases": [
            {"id": "web_of_lies-0", "held_out": False, "input": {"prompt": cases['web_of_lies-0']['input']},
             "oracle": {"answer": cases['web_of_lies-0']['target']}, "max_tokens": 4096},
            {"id": "sarc_triples-0", "held_out": False, "input": {"prompt": cases['sarc_triples-0']['input']},
             "oracle": {"answer": cases['sarc_triples-0']['target']}, "max_tokens": 4096},
            {"id": "temporal_sequence-0", "held_out": False, "input": {"prompt": cases['temporal_sequence-0']['input']},
             "oracle": {"pattern": r"60\s*,\s*1"}, "max_tokens": 4096,
             "graders": [{"id": "regex"}]},
        ],
    }],
}
out = ROOT / 'trials/manifests/fresh-branch-three-v3.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, json.dumps(manifest['groups'][0]['cases'][2]['oracle']))