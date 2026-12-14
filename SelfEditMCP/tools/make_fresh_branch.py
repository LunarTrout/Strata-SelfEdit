"""Fresh bundle to open a new diagnostic branch: three short BBEH cases with verbatim oracles."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
want = ['web_of_lies-0', 'sarc_triples-0', 'temporal_sequence-0']
manifest = {
    "name": "fresh-branch-short-three",
    "promotion": "diagnostic",
    "note": "New bundle so the exhausted logic185 family is not reused. Three short BBEH cases with verbatim targets from bench/bbeh23.json; wall 4096 per case so legs stay cheap.",
    "source": "bench/bbeh23.json (BIG-Bench Extra Hard, arXiv 2502.19187v2)",
    "max_tokens": 4096,
    "reasoning_effort": "off",
    "budget": {"max_total_tokens": 12000},
    "groups": [{
        "id": "fresh_short",
        "defaults": {"driver": {"id": "prompt", "version": "1"}, "graders": [{"id": "contains"}]},
        "cases": [{"id": k, "held_out": False, "input": {"prompt": cases[k]['input']},
                   "oracle": {"answer": cases[k]['target']}, "max_tokens": 4096} for k in want],
    }],
}
out = ROOT / 'trials/manifests/fresh-branch-short-three.json'
out.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(out.name, out.stat().st_size, [(c['id'], c['oracle']['answer']) for c in manifest['groups'][0]['cases']])