"""182: separate choosing the operation from executing it. Identical prefix, no values given.

Arms (all on the same token prefix of ledger-182):
  empty    - continuation as produced, control for dropped tokens;
  opname   - model must name the operation per link before deriving;
  neutral  - restatement instruction with no extra structure.
Verification runs afterwards on the generated chain only (strict and normalized counting).
"""
import json
import sys
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
import logic_checkpoint as lc

CUES = {
    'opname': ('For each statement below write the operation you will apply (copy, invert) before any value.\n'),
    'neutral': ('Restate each statement, then derive one value per line.\n'),
    # Make the operation choice observable WITHOUT breaking verdict parsing:
    # value ends with TRUE/FALSE, operation appended in parentheses after it.
    'opparen': ('End each line with TRUE/FALSE, then name the operation in parentheses: copy or invert.\n'),
}

def prefix():
    rec = json.loads((LAB / 'ledger-182.json').read_text())
    return rec['input'], rec['tokens']

if __name__ == '__main__':
    ids, toks = prefix()
    print('prefix_tokens', len(toks), 'limit', json.loads((LAB / 'ledger-182.json').read_text())['limit'])
    names = sys.argv[1:] or ('empty', 'opname', 'neutral')
    for name in names:
        extra = lc.TOKENIZER.encode(CUES.get(name, ''), parse_special=False)
        assert len(extra) < 40
        r = lc.sample(ids + extra, 393 - len(extra), LAB / f'opchoice-182-{name}.json')
        st, pos, q = lc.inspect_chain(lc.DATA[182]['input'], r['text'])
        print(name, 'tokens', len(r['tokens']), 'status', st, ascii(r['text'][-70:]), flush=True)