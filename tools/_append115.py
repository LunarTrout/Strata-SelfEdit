import io

NL = chr(10)
body = ('6bc3123c на linguini-0 (bbeh23, off/temp 0): прогон 1 ok («talàm», 401), прогон 2 fail («dalom», 382) => exact_match 1 из 2, '
        'distinct_answers 2; отвергнуто до counted-триала. Быстрый контур не различает правку и шум генерации даже на стабильном base-fail кейсе.')
add = NL + NL + '## Урок 111. Стабильный base-fail не делает быстрый прогон различимым' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')