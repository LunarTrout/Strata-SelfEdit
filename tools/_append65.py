import io

NL = chr(10)
add = (NL + NL + '## Урок 65. Пер-кейс метрика надёжнее строки для списочного класса' + NL +
       'blk.13-only d441feed8c22d751629b788b на word_sorting-1 (off): missing=2 extra=0 в обеих партиях (9.4 s / 882 токена и 7.5 s / 751), ' +
       'при этом порядок элементов различается («too, threefold» против «threefold, too»). => missing/extra стабилен 2/2 и совпадает с base-линией.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')