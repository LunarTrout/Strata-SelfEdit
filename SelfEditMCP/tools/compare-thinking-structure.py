"""Compare how the model reasons (structure of its thinking) between base and candidate legs."""
import json
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else 'trials/f803ccaaf23fb2b33e5f1f8b/result.json'
d = json.load(open(path, encoding='utf-8-sig'))


def stats(text):
    text = text or ''
    lines = [l for l in text.split('\n') if l.strip()]
    return {
        'chars': len(text),
        'lines': len(lines),
        'rule_refs': len(re.findall(r'\bRule\s?\d+\b', text)),
        'steps': len(re.findall(r'\bStep\s?\d+', text)),
        'hedges': len(re.findall(r'\b(maybe|unclear|hard to tell|not sure|i think)\b', text, re.I)),
        'conclusions': len(re.findall(r'(?:final answer|## Answer|\*\*Answer)', text, re.I)),
        'self_contradiction': len(re.findall(r'but .*however|wait,', text, re.I)),
    }


for p in d.get('pairs') or []:
    base = p.get('base') or {}
    cand = p.get('candidate') or {}
    print('case=%s verdict=%s reason=%s' % (p.get('case'), p.get('verdict'), p.get('reason')))
    for name, leg in (('base', base), ('candidate', cand)):
        usage = leg.get('usage') or {}
        reasoning = (usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
        print('  %-9s content_chars=%-6d reasoning_tokens=%-6s %s' % (
            name, len(leg.get('content') or ''), reasoning, stats(leg.get('content'))))