import io

NL = chr(10)
add = (NL + NL + '## Урок 57. Сайты не различаются по вреду на одинаковом наборе' + NL +
       'blk.13.ssm_out-only (d441feed8c22d751629b788b, scale 0.05) на трёх кейсах (off, 13.2 s): pass 1 / fail 2 — ' +
       'word_sorting-0 «Thought 3» против «2» (56), time_arithmetic-1 сохранён (388), web_of_lies-0 обрезан при 500. ' +
       'blk.23 Frobenius 0.005 (1cc72cb3) на том же наборе: pass 2 / fail 1; blk.34-only и случайный blk.6 — тот же счётный сдвиг. ' +
       '=> все сайты дают 1–2 потерь из 3, доминирования нет.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Site comparison on identical cases: blk.13-only pass 1 / fail 2, blk.23 cap 0.005 pass 2 / fail 1 => no site dominates harm.' + NL)
print('ok')