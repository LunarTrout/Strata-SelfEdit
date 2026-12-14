t = open('docs/QWEN-LESSONS.md', encoding='utf-8').read()
for n in (238, 242, 245):
    i = t.find(f'Урок {n}')
    print(n, 'found' if i >= 0 else 'MISSING', t[i:i + 60].replace('\n', ' ') if i >= 0 else '')