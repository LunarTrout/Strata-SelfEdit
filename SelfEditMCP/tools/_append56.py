import io

NL = chr(10)
add = (NL + NL + '## Урок 56. Ни один проверенный сайт сохраняет ответ' + NL +
       'word_sorting-0 (effort off, по 1.8 s): blk.13.ssm_out d441feed8c22d751629b788b → «3»; ' +
       'blk.34.ssm_out f0171a152341c2f71c3819e7 → «3»; оба против base «2». ' +
       'Вместе с blk.6 (случайный, 0.5), blk.23 (Frobenius 0.005) и composite-парами — ни один сайт не сохраняет ответ; ' +
       'сдвиг 2→3 универсален для rank-1 правок выходных проекций.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Site search: blk.13 and blk.34 single-site at 0.05 both give "3" vs base "2" => no site preserves the answer.' + NL)
print('ok')