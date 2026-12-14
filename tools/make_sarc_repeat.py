"""Cheap repeatability probe: single case sarc_triples-0, wall 512, final_line grader."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
c = [x for x in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases'] if x['id'] == 'sarc_triples-0'][0]
manifest = {
    "name": "sarc-repeat-only",
    "promotion": "diagnostic",
    "note": "Repeatability control for the cheapest real failure found in this window (last line '1,0,1' vs oracle '1,1,0', 6 completion tokens).",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 512,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 1024},
    "groups": [{"id": "sarc_only",
                "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "final_line"}]},
                "cases": [{"id": "sarc_triples-0", "held_out": False, "input": {"prompt": c['input']},
                           "oracle": {"answer": c['target']}, "max_tokens": 512}]}],
}
out = ROOT / 'trials/manifests/sarc-repeat-only.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, c['target'])