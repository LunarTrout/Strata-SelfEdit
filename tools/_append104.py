import io

NL = chr(10)
body = ('base-flip-rate.py по 673 result.json: 183 кейса с парными вердиктами, 83 конфликтуют => rate 0.4536 '
        '(word_sorting-1 n=15: both_failed/loss/tie/win). Одиночный win/loss не различает правки; нужен агрегат по '
        'нескольким триалам. Грабли: данные лежат в d["pairs"], а не в d["cases"].')
add = NL + NL + '## Урок 101. 45% кейсов дают конфликтующие вердикты между триалами' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')