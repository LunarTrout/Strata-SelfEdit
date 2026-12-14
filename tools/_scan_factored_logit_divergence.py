"""Measure logit divergence of factored adapters vs base on transition-a prefix; rank by delta norm."""
import json, glob, os, struct, sys, uuid, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fastloop", ROOT / "tools" / "fast-loop.py")
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl)

tokens = fl.read_tokens(ROOT / 'trials/tokens/g-transition-a.tokens')
base, _ = fl.logits_for(tokens)


def build_desc(prop_path, layer, scale=1.0):
    p = json.load(open(ROOT / prop_path))
    L = p.get('lefts') or [p.get('left')]
    R = p.get('rights') or [p.get('right')]
    rank = p.get('rank', len(L))
    tmp = ROOT / 'trials' / 'projection' / uuid.uuid4().hex; tmp.mkdir(parents=True); files = []
    for key, vecs in (('left', L), ('right', R)):
        vals = [scale * v for row in vecs for v in row]
        out = tmp / f'f.{key}'; out.write_bytes(struct.pack(f'<{len(vals)}f', *vals)); files.append(out.as_posix())
    desc = tmp / 'factored.cfg'; desc.write_text(f'{layer} {rank} {files[0]} {files[1]}\n')
    return tmp, desc


rows = []
for p in glob.glob('adapters/*.json'):
    name = os.path.basename(p)[:-5]
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if not d.get('format', '').endswith('factored.v1'):
        continue
    comp = (d.get('components') or [{}])[0]
    layer = comp.get('layer'); ref = comp.get('proposal_ref')
    if not ref or not (ROOT / ref).exists():
        continue
    try:
        tmp, desc = build_desc(ref, layer)
        cand, _ = fl.logits_for(tokens, desc)
        (tmp / 'factored.cfg').unlink(missing_ok=True)
        delta = max(abs(c - b) for c, b in zip(cand, base))
        rows.append((delta, name[:12], layer))
    except Exception as e:
        pass
rows.sort(reverse=True)
print('top divergence factored adapters on transition-a:')
for delta, name, layer in rows[:8]:
    print(round(delta, 3), name, 'L', layer)