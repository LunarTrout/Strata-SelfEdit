import io

NL = chr(10)
add = (NL + NL + '## Урок 82. Знак-зависимый отклик на omission-классе: alpha=-1 исправляет, alpha=+1 нет' + NL +
       'blk.23.attn_output, difference_norm 0.604259, word_sorting-1 (bbeh-hard-mt, off/temp 0): alpha -1 (86da7e530f537a53cd86183f) -> ok true, ответ дословно равен target, 749 токенов, 7.8 s; alpha +1 (37cfaba1c828e27519d13c95) -> fail, пропущены companion и demonstrations, 1621 токенов, при base_ok false. ' +
       '=> первый знак-зависимый отклик внутри одного класса; кандидат отправлен в харнесс cb07cdf69ca33c59a61f0928 против baseline 94831556.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')