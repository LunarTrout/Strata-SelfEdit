import io

NL = chr(10)
add = (NL + NL + '## Урок 62. Класс ошибки в сортировке — потеря и перестановка элементов' + NL +
       'word_sorting-1 (off, 14.8 s) для ecffda4fa6f32508f57584ba: got содержит 21 элемент против target из 24 — потеряны ' +
       '«companion», «demonstrations», «fatten», «muslim»; truncated false. Итог пер-кейс: все три кейса fail3 совпадают по знаку с base-линией ' +
       '(boolean_expressions-0 ok, два fail) => знак не даёт улучшений; класс проверяемого ошибочного шага — неполнота/перестановка списка.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')