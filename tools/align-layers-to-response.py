"""Which layer's candidate direction points along the measured pass/fail response? CPU, with control."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


def main(adapter, ids):
    spec = json.load(open(Path('adapters') / (adapter + '.json'), encoding='utf-8-sig'))
    comps = spec['components'] if isinstance(spec['components'], list) else [spec['components']]
    bank = e.get_bank(ids, e.g.load(Path('leader.json')))
    rng = np.random.default_rng(1)
    out = []
    for comp in comps:
        prop = json.load(open(comp['proposal_ref'], encoding='utf-8-sig'))
        a = unit(prop['lefts'][0])
        tag = 'L%d' % comp['layer']
        cosines, ctrls = [], []
        for rec in bank:
            br = rec['branches']
            if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
                continue
            diff = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
            if np.linalg.norm(diff) == 0:
                continue
            cosines.append(float(unit(a) @ unit(diff)))
            ctrls.append(float(unit(rng.standard_normal(len(a))) @ unit(diff)))
        if cosines:
            out.append(dict(layer=comp['layer'], tensor=comp['tensor'], scale=comp.get('scale'),
                            cos_response=round(float(np.mean(cosines)), 4), cos_random=round(float(np.mean(ctrls)), 4),
                            n=len(cosines)))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2].split(','))