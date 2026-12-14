"""Cheapest bundle giving several pairs per trial, so repeats are affordable."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
want = [('sarc_triples-0', 512), ('multistep_arithmetic-0', 1024), ('nycc-0', 512)]
manifest = {
    "name": "power-cheap-three",
    "promotion": "diagnostic",
    "note": "Three short BBEH cases with verbatim targets and per-case walls sized from measured spend (6/139 tokens seen); intent is affordable repeats of paired verdicts, which are the only valid criterion after lessons 189/196/198/201.",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 1024,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 4096},
    "groups": [{
        "id": "cheap3",
        "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "final_line"}]},
        "cases": [{"id": k, "held_out": False, "input": {"prompt": cases[k]['input']},
                   "oracle": {"answer": cases[k]['target']}, "max_tokens": w} for k, w in want],
    }],
}
out = ROOT / 'trials/manifests/power-cheap-three.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, [(c['id'], c['max_tokens']) for c in manifest['groups'][0]['cases']])