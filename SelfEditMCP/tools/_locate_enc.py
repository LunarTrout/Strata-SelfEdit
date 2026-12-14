raw = open('docs/QWEN-LESSONS.md', 'rb').read()
# find first byte >= 0x80 and show context
for i, b in enumerate(raw):
    if b >= 0x80:
        print('first high byte at', i, 'context', repr(raw[i-30:i+30]))
        break
# count high bytes
hb = sum(1 for b in raw if b >= 0x80)
print('high bytes total', hb, 'of', len(raw))