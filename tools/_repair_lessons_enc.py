raw = open('docs/QWEN-LESSONS.md', 'rb').read()
# Head UTF-8, tail cp1251. Strategy: split into lines, decode each line trying utf-8 then cp1251.
lines = raw.split(b'\n')
out = []
fixed = 0
for ln in lines:
    if not ln:
        out.append(ln)
        continue
    try:
        out.append(ln.decode('utf-8').encode('utf-8'))
    except UnicodeDecodeError:
        try:
            out.append(ln.decode('cp1251').encode('utf-8'))
            fixed += 1
        except UnicodeDecodeError:
            out.append(ln)
open('docs/QWEN-LESSONS.md', 'wb').write(b'\n'.join(out))
print('lines fixed (cp1251->utf8):', fixed, 'of', len(lines))
# verify
data = open('docs/QWEN-LESSONS.md', 'rb').read()
try:
    data.decode('utf-8')
    print('final: valid utf-8')
except UnicodeDecodeError as e:
    print('final still bad at', e.start)