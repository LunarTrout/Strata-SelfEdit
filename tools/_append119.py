import io

NL = chr(10)
body = ('job 22c16624 (1cc72cb3, Frobenius 0.005, bbeh-hard, off, 4 кейса): inconclusive, wins 0 / losses 1 / ties 1 / BF 2, 40.3 s; '
        'word_sorting-0 base passed 192 -> candidate failed 90 (ratio 0.469) => truncation-flag сработал, предсказание «без loss» опровергнуто. '
        'Третий независимый инстанс даёт тот же паттерн: потеря там, где base проходил.')
add = NL + NL + '## Урок 115. Три инстанса — один паттерн; guard длины предсказываетloss за 40 s' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')