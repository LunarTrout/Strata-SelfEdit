"""Read Yes/No preference gaps for every arm of one diagnostic run (CPU only)."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
from tools.mk_tokens import load_tokenizer

PACK = ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'


from step_signal import labels
from step_causal import gap

def main(run_id):
    import re
    if not re.fullmatch('[a-f0-9]{32}', run_id):
        raise ValueError('Pass the full run id')
    out = ROOT / 'trials/projection' / run_id / 'output'
    y,sy,n,sn = labels()
    result = json.loads((out / 'result.json').read_text(encoding='utf-8-sig'))
    gaps = {}
    for i,case in enumerate(result['cases']):
        arm=case['case']
        path=out/f"{i:02}-{arm}.logits"
        if hashlib.sha256(path.read_bytes()).hexdigest()!=case['logits_sha256']:
            raise ValueError('Wrong logits')
        if arm=='base' and i==len(result['cases'])-1:
            arm='rollback'
        if arm in gaps: raise ValueError('Repeated arm name')
        gaps[arm]=gap(np.fromfile(path,'<f4'),[y,sy],[n,sn])
    if 'base' not in gaps or 'rollback' not in gaps:
        raise ValueError('Missing bracketing controls')
    noise=abs(gaps['base']-gaps['rollback'])
    change={k:v-(gaps['base']+gaps['rollback'])/2 for k,v in gaps.items() if k not in ('base','rollback')}
    before = np.fromfile(out / '01-patch.before.f32', dtype=np.float32) if (out / '01-patch.before.f32').exists() else None
    after = np.fromfile(out / '01-patch.after.f32', dtype=np.float32) if (out / '01-patch.after.f32').exists() else None
    donor_path = out / 'donor.f32'
    donor_hit = bool(after is not None and donor_path.exists()
                      and np.array_equal(after, np.fromfile(donor_path, dtype=np.float32)))
    print(json.dumps({'run': run_id[:12], 'gaps': gaps, 'base_drift':noise, 'delta_vs_midpoint':change,
                      'patch_shift_l2': float(np.linalg.norm(after - before)) if before is not None and after is not None else None,
                      'after_equals_donor': donor_hit,
                      'logit_compare': result.get('logits_compare')}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])