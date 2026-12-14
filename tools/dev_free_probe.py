"""Prepare an official-dev free-continuation probe: tokens, gold answer, and a pre-run prediction."""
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
    tok = load_tokenizer(PACK)
    ids = tok.encode(case['input'], parse_special=True)
    gold = case.get('target') or case.get('answer')
    print(json.dumps({'case': case_id, 'tokens': len(ids), 'gold': gold,
                      'grader_keys': [k for k in case.keys() if k not in ('input',)]}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])