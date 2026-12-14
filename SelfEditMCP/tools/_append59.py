import io

NL = chr(10)
add = (NL + NL + '## Урок 59. Равный счёт против base-линии не означает эквивалентности' + NL +
       'fail3, effort off: base-линия pass 1 / fail 2; blk.13.ssm_out-only d441feed8c22d751629b788b (0.05) — тоже pass 1 / fail 2, ' +
       'но состав иной: boolean_expressions-0 сохранён «(E)» (1269 токенов), word_sorting-1 fail со смещённым порядком («embark», «bobble»), ' +
       'web_of_lies-1 fail («yes, no, no» против «no, yes, no»). => одинаковый счёт скрывает разные ошибки; нужен пер-кейс критерий.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')