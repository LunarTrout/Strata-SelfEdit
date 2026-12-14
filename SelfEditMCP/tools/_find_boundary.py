raw = open('docs/QWEN-LESSONS.md', 'rb').read()
# Head is UTF-8; tail is cp1251. Find boundary: first position where utf-8 decode fails.
def try_decode(b):
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        return None
# locate first bad byte
bad = None
for i in range(len(raw)):
    if try_decode(raw[:i+1]) is None and raw[i] >= 0x80:
        # check if this byte starts a valid utf-8 seq
        bad = i
        break
print('first suspicious byte', bad, repr(raw[bad:bad+10]) if bad else None)