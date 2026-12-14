import json, glob
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    pairs = r.get('pairs')
    if not pairs:
        continue
    s = pairs[0].get('params', {}).get('sampling', {})
    print('sampling keys', list(s.keys()) if isinstance(s, dict) else type(s).__name__)
    print('temp', s.get('temperature'), 'seed', s.get('seed'), 'top_k', s.get('top_k'), 'top_p', s.get('top_p'))
    break