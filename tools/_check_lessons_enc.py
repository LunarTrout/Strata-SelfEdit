raw = open('docs/QWEN-LESSONS.md', 'rb').read()
for enc in ('utf-8', 'cp1251', 'utf-16', 'latin-1'):
    try:
        raw.decode(enc)
        print(enc, 'OK')
        break
    except Exception as e:
        print(enc, 'FAIL', str(e)[:60])