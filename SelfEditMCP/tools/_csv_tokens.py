import json,pathlib
for tag in ('fail','pass'):
    src=pathlib.Path('trials/tokens/pair320-%s.tokens'%tag)
    raw=src.read_text(encoding='utf-8-sig').strip()
    try: toks=json.loads(raw)
    except Exception: toks=[int(x) for x in raw.split(',')]
    dst=pathlib.Path('trials/tokens/pair320-%s.csv'%tag)
    dst.write_text(','.join(str(int(t)) for t in toks),encoding='utf-8')
    print(tag,len(toks),'->',dst, dst.stat().st_size)
