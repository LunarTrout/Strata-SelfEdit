import json, glob, os
found = 0
for p in glob.glob('trials/**/*.json', recursive=True):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    if 'bundle_sha256' in d:
        print(p.replace('\\', '/')[-60:], 'adapter', str(d.get('adapter_id'))[:10], 'bundle', str(d.get('bundle_sha256'))[:10])
        found += 1
    if found >= 6:
        break
print('found with bundle_sha256:', found)