"""Extract the real prompt prefix of one episode and check its length against usage.prompt_tokens."""
import json, sys


def main(leg_path):
    leg = json.load(open(leg_path, encoding='utf-8-sig'))
    sess = leg.get('pi_session')
    print('session', sess)
    kinds = {}
    token_hits = []
    with open(sess, encoding='utf-8-sig') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            kinds[rec.get('type')] = kinds.get(rec.get('type'), 0) + 1
            blob = json.dumps(rec)
            for key in ('tokens', 'input_ids', 'prompt_tokens'):
                if key in blob:
                    token_hits.append((rec.get('type'), key))
    print('record types', kinds)
    print('token-bearing records', token_hits[:6], 'count', len(token_hits))
    usage = leg.get('usage') or {}
    print('usage keys', sorted(usage.keys()), 'prompt_tokens', usage.get('prompt_tokens'))


if __name__ == '__main__':
    main(sys.argv[1])