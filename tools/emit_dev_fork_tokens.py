"""Write the fork-prefix token ids for an official dev case (CPU only)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from mk_tokens import load_tokenizer

PACK = ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'


def main(case_id, out_name):
    data = json.loads((ROOT / 'bench/bbeh-hard.json').read_text(encoding='utf-8-sig'))
    cases = data['cases'] if isinstance(data, dict) else data
    case = next(c for c in cases if isinstance(c, dict) and c.get('id') == case_id)
    marker = 'Thought %s:' % str(case['target'])
    idx = case['input'].find(marker)
    assert idx > 0, 'marker missing'
    tok = load_tokenizer(PACK)
    ids = tok.encode(case['input'][:idx], parse_special=True)
    (ROOT / 'trials/step-lab' / out_name).write_text(','.join(map(str, ids)))
    print(json.dumps({'case': case_id, 'gold': str(case['target']), 'tokens': len(ids), 'file': out_name}))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])