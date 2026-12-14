"""Format-independent local metric: how many partner exchanges a leg actually performed.

Counts any line that names exactly two people and asserts a switch/arrow/dash relation,
then reports the count for base and candidate of a trial side by side.
"""
import json
import re
import sys

SWITCH = re.compile(r'(switch|↔|\u2194|swap)', re.I)
PAIR = re.compile(r'\b([A-Z][a-z]+)\s*(?:&|and|↔|->|→|=|–|-)\s*([A-Z][a-z]+)\b')


def count(text):
    lines = 0
    last_index = 0
    for line in text.split('\n'):
        if SWITCH.search(line) and PAIR.search(line):
            lines += 1
            nums = re.findall(r'(?<!\w)(\d{1,3})(?:\.|:|\))', line)
            if nums:
                last_index = max(last_index, int(nums[0]))
    return lines, last_index


for path in sys.argv[1:]:
    d = json.load(open(path, encoding='utf-8-sig'))
    legs = d.get('pairs') or []
    for leg in legs:
        for side in ('base', 'candidate'):
            content = (leg.get(side) or {}).get('content') or ''
            if not content:
                continue
            lines, idx = count(content)
            usage = (leg.get(side) or {}).get('usage') or {}
            print('%s %-9s swap_lines=%-4d max_index=%-4d completion=%s' % (
                path.split('\\')[-2], side, lines, idx, usage.get('completion_tokens')))