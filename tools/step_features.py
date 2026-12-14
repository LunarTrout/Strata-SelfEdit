"""Fit-split baselines for the correctness signal: raw preference gap vs step length vs chance."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from step_signal import observations, np, D


def token_len(text):
    return len(_TOK.encode(text))


_TOK = None


def main(split='fit'):
    global _TOK
    from tools.mk_tokens import load_tokenizer
    pack = Path(__file__).resolve().parents[2] / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'
    _TOK = load_tokenizer(pack)
    groups = observations(split)
    rows = []
    for g in groups:
        gi, gv, _ = g['good']
        bi, bv, _ = g['bad']
        rows.append(dict(index=int(gi), gap_good=float(np.mean(gv)), gap_bad=float(np.mean(bv)),
                         delta=float(gi - bi) * 0 + float(np.mean(gv)) - float(np.mean(bv))))
    for r in rows:
        rec = [x for x in _RECS if x['index'] == r['index']][0]
        r['len_good'] = token_len(rec['good'])
        r['len_bad'] = token_len(rec['bad'])
        r['length_pred'] = r['len_good'] - r['len_bad']
    gap_sign = sum(1 for r in rows if r['delta'] > 0)
    len_sign = sum(1 for r in rows if r['length_pred'] > 0)
    both = sum(1 for r in rows if (r['delta'] > 0) == (r['length_pred'] > 0))
    print(json.dumps({'split': split, 'n': len(rows), 'gap_positive': gap_sign, 'longer_good': len_sign,
                      'agreement': both, 'rows': rows}, indent=1))


if __name__ == '__main__':
    from step_lab import pairs
    _RECS = [r for r in pairs()]
    main(sys.argv[1] if len(sys.argv) > 1 else 'fit')