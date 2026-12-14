import io

NL = chr(10)
add = (NL + NL + '## Урок 94. Factored l13 меняет форму вывода: 55 токенов вместо 750–1650' + NL +
       '8c8d7e9c0372e007f54d42e9 (ridge-l13 ssm_out, rank 1) на bbeh-hard-mt off/temp 0: word_sorting-0 -> «3» против «2», fail, 55 токенов / 1.8 s; time_arithmetic-0 -> ok true («[Emma, Lily]», 1655 токенов). ' +
       '=> короткий вывод делает вердикты по сортировке несопоставимыми с бюджетными прогонами (ср. урок 67); механизм меняет форму, а не только содержимое.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')