"""Local criterion: does the stated conclusion match the emitted answer label?

Detects the last substantive claim in the body and the final label, then reports
agreement rate per verdict side. Uses only stored leg text (no answer selection).
"""
import glob
import json
import re
from collections import Counter

NEG = re.compile(r'(does not|not build|no power plant|cannot be proved)', re.I)
POS = re.compile(r'(builds a power plant|is proved|can be proved)', re.I)
LABEL = re.compile(r'(?:final answer|## Answer|\*\*Answer\s*:?)\s*:?\s*(proved|disproved|unknown)', re.I)


def polarity(text):
    tail = text[-1200:]
    labels = LABEL.findall(tail)
    label = labels[-1].lower() if labels else None
    neg = len(NEG.findall(tail))
    pos = len(POS.findall(tail))
    claim = 'neg' if neg > pos else ('pos' if pos > neg else 'none')
    return label, claim


tally = Counter()
examples = []
for path in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        continue
    for p in d.get('pairs') or []:
        verdict = p.get('verdict')
        for side in ('base', 'candidate'):
            text = (p.get(side) or {}).get('content') or ''
            label, claim = polarity(text)
            if label is None or claim == 'none':
                tally[(verdict, side, 'undetectable')] += 1
                continue
            expect = 'pos' if label == 'proved' else ('neg' if label == 'disproved' else 'unknown')
            agree = (expect == claim)
            tally[(verdict, side, str(agree))] += 1
            if not agree and len(examples) < 6:
                examples.append((path.split('\\')[-2], verdict, side, label, claim))

for key in sorted(tally):
    print('%-14s %-9s agree=%-13s n=%d' % (key[0], key[1], key[2], tally[key]))
print('mismatch examples:', examples[:6])