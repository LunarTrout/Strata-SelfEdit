import io

NL = chr(10)
add = (NL + NL + '## Урок 70. Быстрый контур не предсказывает харнесс; base недетерминирован между триалами' + NL +
       'time_arithmetic-0, bundle 1d8218bd, effort off, temp 0: независимая base-нога b081dcc0 — fail (1656 токенов), web_of_lies-0 pass; ' +
       'в candidate-триале 80e1421a930cbb28e935048b тот же кейс base ПРОШЁЛ, кандидат d441feed — fail => verdict loss. ' +
       'Быстрый контур давал base 0/2 и кандидата 2/2 в двух партиях — это не переносится. Вывод: вердикты принимаются только в харнессе, ' +
       'а различение правок требует нескольких независимых триалов на одном bundle.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')