"""Extract gen token ids from trajectory message_end events for grounded CAA contrast."""
import json, sys
from pathlib import Path

path = sys.argv[1]
lines = Path(path).read_text(encoding='utf-8').splitlines()
me = [json.loads(l) for l in lines if json.loads(l).get('type') == 'message_end']
print('n message_end', len(me))
if me:
    m = me[-1].get('message', {})
    print('msg keys', list(m.keys())[:12])
    print('tokens?', 'tokens' in m, 'usage', m.get('usage'))
    content = m.get('content')
    print('content type', type(content), 'len', len(str(content)))