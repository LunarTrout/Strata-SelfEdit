import io

NL = chr(10)
add = (NL + NL + '## Урок 92. Перенос знака частичен:增益 на ta-1, wol-1 падает как base' + NL +
       '86da7e53 (alpha -1, omission-класс) на bbeh-hard-mt off/temp 0: time_arithmetic-1 ok true («unanswerable», 408 токенов, 5.2 s), web_of_lies-1 fail («yes, no, no» против «no, yes, no», 2422, 23.5 s) при base_ok false => не регрессия. ' +
       'Прогноз сохранения pass на wol-1 не сбылся; перенос знака подтверждён лишь частично (1 из 2).' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')