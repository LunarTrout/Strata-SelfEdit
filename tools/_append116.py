import io

NL = chr(10)
body = ('quick_eval job 802df71d (6bc3123c, bbeh-hard, off, 4 кейса): inconclusive — wins 0, losses 1, ties 1, both_failed 2, 36.9 s, RAM 8.12 GB. '
        'word_sorting-0: base passed (192) -> candidate failed (57) = loss; time_arithmetic-0 оба обрезаны по 1000; time_arithmetic-1 tie (404/513). '
        'Вывод: правка вредит там, где base проходил => смена механизма, не дозы.')
add = NL + NL + '## Урок 112. quick_eval за 37 s отверг Frobenius-0.02 инстанс' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')