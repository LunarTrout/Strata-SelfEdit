import io

NL = chr(10)
add = (NL + NL + '## Урок 67. Бюджет кейса — конфаундер, а не правка' + NL +
       'base без адаптера на word_sorting-0: suite bbeh-hard (max_tokens 700) -> «2» ok true; suite bbeh-hard-mt (max_tokens 4096) -> «3» ok false (119 токенов). ' +
       '=> «правка ломает ответ» частично объясняется бюджетом; сравнения допустимы только внутри одного suite/бюджета.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')