"""Can the 182 success/fail continuations be aligned for a matched contrast? Token-level check."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
rec = json.loads((LAB / 'ledger-182.json').read_text())
a = rec['input'] + json.loads((LAB / 'opchoice-rep0-opname.json').read_text())['tokens']
b = rec['input'] + json.loads((LAB / 'opchoice-rep1-opname.json').read_text())['tokens']
print('len_success', len(a), 'len_fail', len(b), 'prompt', len(rec['input']))
common = 0
for i in range(min(len(a), len(b))):
    if a[i] != b[i]:
        break
    common += 1
print('common_prefix_tokens', common)
tail_a, tail_b = a[common:], b[common:]
print('tail_lens', len(tail_a), len(tail_b), 'identical_tail', tail_a == tail_b)