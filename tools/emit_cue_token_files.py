"""Token files for bare vs structured-cue on fresh cases (for margin screening)."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
OUT = Path(__file__).resolve().parents[1] / 'trials' / 'tokens'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
CUE = 'Derive one line per statement as "speaker: true" or "speaker: false", then answer in question order.\n'
for i in (91, 99):
    ids = lc.ids_for(i)
    for arm, cue in (('bare', ''), ('cue', CUE)):
        extra = lc.TOKENIZER.encode(cue, parse_special=False) if cue else []
        p = OUT / f'marg-{i}-{arm}.tokens'
        p.write_text(','.join(map(str, ids + extra)))
        print(p.name, len(ids) + len(extra))