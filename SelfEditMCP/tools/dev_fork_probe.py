"""Localize the fork in an official dev case: prefix up to the target step, tokens and prediction."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from mk_tokens import load_tokenizer

PACK = ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'


def main(case_id):
    data = json.loads((ROOT / 'bench/bbeh-hard.json').read_text(encoding='utf-8-sig'))
    cases = data['cases'] if isinstance(data, dict) else data
    case = next(c for c in cases if isinstance(c, dict) and c.get('id') == case_id)
    text = case['input']
    gold = str(case['target'])
    marker = 'Thought %s:' % gold
    idx = text.find(marker)
    prefix = text[:idx] if idx >= 0 else text
    tok = load_tokenizer(PACK)
    full = len(tok.encode(text, parse_special=True))
    pre = len(tok.encode(prefix, parse_special=True))
    print(json.dumps({'case': case_id, 'gold': gold, 'marker_found': idx >= 0,
                      'full_tokens': full, 'prefix_tokens': pre, 'max_tokens_case': case.get('max_tokens'),
                      'prefix_tail': prefix[-120:]}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])