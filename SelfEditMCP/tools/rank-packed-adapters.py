"""Rank every packed adapter in the archive by predicted shift and protected cost (CPU only)."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import evolution as e
import numpy as np


def factor(c, side, dim):
    h = c[side + '_sha256']
    raw = (ROOT / 'adapters' / 'factors' / (h + '.f32')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h
    return np.frombuffer(raw, '<f4').reshape(c['rank'], c[dim]).astype(float)


def main(tids):
    leader = e.g.load(ROOT / 'leader.json')
    bank = e.get_bank(tids.split(','), leader)
    out = []
    for path in sorted((ROOT / 'adapters').glob('*.json')):
        try:
            a = json.loads(path.read_text(encoding='utf-8-sig'))
            comps = a['components']
            if a.get('model') != leader['trunk']:
                continue
        except Exception:
            continue
        pred, prot, inrm = [], [], []
        for c in comps:
            L, R = factor(c, 'left', 'output_dim'), factor(c, 'right', 'input_dim')
            lab = 'L%d' % c['layer']
            scale = float(c.get('scale', 1.0))
            for d in bank:
                br = d['branches']
                if lab not in br.get('source', {}).get('files', {}):
                    continue
                x, _ = e.snapshot(d, 'source', lab)
                delta = scale * ((x.astype(float) @ R.T) @ L)
                pred.append(float(np.linalg.norm(delta)))
                inrm.append(float(np.linalg.norm(x)))
                if lab in br.get('protected', {}).get('files', {}):
                    xp, _ = e.snapshot(d, 'protected', lab)
                    dp = scale * ((xp.astype(float) @ R.T) @ L)
                    prot.append(float(np.linalg.norm(dp)))
        if pred:
            out.append(dict(adapter=path.stem, layers=[c['layer'] for c in comps],
                            mean_pred=float(np.mean(pred)), max_pred=max(pred),
                            pred_over_input=float(np.mean(pred) / np.mean(inrm)),
                            prot_over_src=(float(np.mean(prot) / np.mean(pred)) if prot and pred else None),
                            protected_cost=(float(np.mean(prot)) if prot else None)))
    plausible = [r for r in out if r['protected_cost'] is not None and 0 < r['pred_over_input'] <= 1.0]
    out.sort(key=lambda r: -r['pred_over_input'])
    print(json.dumps({'n': len(out), 'plausible_count': len(plausible), 'plausible': plausible[:8], 'top': out[:6]}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])