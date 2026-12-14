import io

NL = chr(10)
body = ('stable-verdict-cases.py 4: 242 кейсов, 95 с >=4 триалами; единогласные tie — time_arithmetic-0-copy-0/1 (9 trials), '
        'state-step-37 (8), dyck_languages-0-copy-0/1 (6). Подтверждения строить на этих кейсах вместо случайных '
        '(конфликтность 0.4536 измерена ранее).')
add = NL + NL + '## Урок 102. Кейсы с единогласным вердиктом как основа confirm-bundles' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')