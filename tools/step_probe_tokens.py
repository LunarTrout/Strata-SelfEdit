"""Emit probe tokens for one fit pair so local diagnostics can reuse the exact prefix."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from step_lab import pairs, pref, PACK, D
from tools.mk_tokens import load_tokenizer
from serve.frontend import ChatTemplate


def main(index, side, out_name):
    tok = load_tokenizer(PACK)
    template = ChatTemplate(PACK / 'chat_template.jinja')
    rec = next(r for r in pairs() if r['index'] == int(index) and r['split'] == 'fit')
    ids = pref(rec, side, tok, template)
    (D / out_name).write_text(','.join(str(i) for i in ids))
    print(json.dumps({'index': index, 'side': side, 'tokens': len(ids), 'file': str(D / out_name)}))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])