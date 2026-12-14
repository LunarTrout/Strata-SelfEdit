import io

NL = chr(10)
add = (NL + NL + '## Урок 74. Направление из activаций: 0 wins / 2 ties / 2 both_failed' + NL +
       'adapter 5d38932a8099e73952237e41 (blk.23.attn_output, difference_norm 1.751834, artifact 6cceaa6da417f38f), bundle b653a77c, 4 независимых кейса, off/temp 0, 94.5 s, tokens 13616: wins **0**, ties **2** («both passed» на time_arithmetic-0 и web_of_lies-0), both_failed **2**, losses 0, tokens_saved_on_joint_pass **-88**. ' +
       'Ключ: base прошёл time_arithmetic-0 здесь, хотя baseline-нога 94831556 дала fail на том же кейсе => недетерминизм base между триалами повторно подтверждён; быстрый контур предсказал win — не сбылось. ' +
       'Вывод: измеренное направление удерживает ответы (0 потерь) и не даёт эффекта; следующий шаг меняет механизм (класс ошибки/слой), а не дозу.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')