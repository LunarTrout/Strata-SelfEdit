"""Bundle of the three cases measured as stable failures, with walls above observed spend."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
want = [('sarc_triples-0', 512), ('nycc-0', 1024), ('multistep_arithmetic-0', 2048)]
manifest = {
    "name": "stable-fail-three",
    "promotion": "diagnostic",
    "note": "Three cases measured 0/3 across restatements (lesson 221); walls raised above observed spend so failures are not truncation artefacts (nycc hit 512 twice, multistep hit 1024 three times).",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 2048,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 6000},
    "groups": [{
        "id": "stable_fail",
        "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "final_line"}]},
        "cases": [{"id": k, "held_out": False, "input": {"prompt": cases[k]['input']},
                   "oracle": {"answer": cases[k]['target']}, "max_tokens": w} for k, w in want],
    }],
}
out = ROOT / 'trials/manifests/stable-fail-three.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, [(c['id'], c['max_tokens']) for c in manifest['groups'][0]['cases']])