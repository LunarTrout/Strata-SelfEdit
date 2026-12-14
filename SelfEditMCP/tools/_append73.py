import io

NL = chr(10)
add = (NL + NL + '## Урок 73. Single-slot контроль не улучшает base-fail кейсы при согласованном бюджете' + NL +
       'bc847d20ff57664483a7dd0c (single-slot control) на bbeh-hard-mt, off: word_sorting-1 fail (пропущены clergymen/muslim; 1151 токен), time_arithmetic-0 fail («[Lily, Emma]» против «[emma, lily]», 865 токенов) => pass 0 / fail 2 за 20.2 s. ' +
       '=> контрольный механизм не создаёт улучшения там, где base падает; правка blk.13 при том же бюджете давала 2/2 на других кейсах. Различение сохраняется только при согласованном suite.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')