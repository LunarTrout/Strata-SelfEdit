import io

NL = chr(10)
body = ('paired-delta-table.py (порог 6 строк) по quick_eval-джобам: 728a5e09 — win 13 / loss 4 (net +9, 39 строк); '
        '096ad1ec — 6/2 (+4); 931180eb — 4/2 (+2); 1121f762 — 2/6 на 56 строках. Грабля: ключи вердиктов win/loss, а не wins/losses (net был всегда 0). '
        'Лидер требует свежей counted-проверки; старые wins отозваны как артефакты.')
add = NL + NL + '## Урок 126. Таблица парных дельт нашла лидера 728a5e09 (+9)' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')