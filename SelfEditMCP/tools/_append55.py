import io

NL = chr(10)
add = (NL + NL + '## Урок 55. Случайный контроль даёт тот же детерминированный сдвиг' + NL +
       'word_sorting-0 (effort off), три свежие партии: base «2»; измеренное направление 1cc72cb3 (Frobenius 0.005, слой 23) → «3»×3; ' +
       'равномощный случайный be526b1e (blk.6, scale 0.5, seed 12345) → «3», «3», «3» (rand-batch-0..2.json, 3.4 s). ' +
       '=> сдвиг 2→3 детерминирован и не специфичен к направлению/слою; эффект принадлежит классу «любое rank-1扰动 выходной проекции». ' +
       'Значит локальный критерий должен измерять сохранение ответа, а не寻找 полезного направления.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Random control equals measured direction: both give "3" x3 vs base "2" => shift is class-generic.' + NL)
print('ok')