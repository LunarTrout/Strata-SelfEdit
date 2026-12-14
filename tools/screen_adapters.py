"""Cheap within-run screening helper for projection diagnostics.

Measured facts that shaped this tool:
- absolute margins drift between runs (2.9299 / 3.8901 / 4.5598 on the same prefix),
- patch-minus-base delta is NOT reproducible across runs (bd991b55: +0.915 vs -0.4931),
- run manifests do not carry adapter_id, so a run must be attributed by the call that created it.
Therefore deltas are only usable as order-of-magnitude estimates, never as pass/fail criteria;
paired trials remain the only valid evidence (lessons 189, 196, 198).

Usage:
  python -X utf8 tools/screen_adapters.py <run-dir> [margin-token-a] [margin-token-b]
Prints norm(before), norm(delta) and margins for both arms when the files exist.
"""
import struct, sys
from pathlib import Path


def f32(p):
    b = p.read_bytes()
    return list(struct.unpack('<%df' % (len(b) // 4), b))


def main():
    out = Path(sys.argv[1]) / 'output'
    if not out.exists():
        print('no output yet', out)
        return
    before = out / '00-base.before.f32'
    after = out / '01-patch.after.f32'
    if before.exists() and after.exists():
        b, a = f32(before), f32(after)
        nb = sum(x * x for x in b) ** 0.5
        nd = sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
        print('norm_before', round(nb, 4), 'norm_delta', round(nd, 4))
    for tag in ('00-base', '01-patch'):
        lp = out / f'{tag}.logits'
        if not lp.exists():
            continue
        lg = f32(lp)
        pair = [int(x) for x in sys.argv[2:4]] if len(sys.argv) > 3 else []
        margin = (lg[pair[0]] - lg[pair[1]]) if len(pair) == 2 else None
        print(tag, 'margin', margin, 'argmax', max(range(len(lg)), key=lg.__getitem__))


if __name__ == '__main__':
    main()