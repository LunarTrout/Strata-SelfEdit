import io

NL = chr(10)
body = ('job f83dd3c4 (13f5bfe4, Frobenius 0.001, bbeh-hard, off, 4 кейса): inconclusive, wins 0 / losses 1 / ties 1 / BF 2, 37.9 s; '
        'word_sorting-0 base passed 192 -> candidate failed 57 (ratio 0.297). Значит даже 0.001 даёт обрыв длины; дозовый lever исчерпан '
        '(0.05/0.02/0.005/0.001 — один паттерн), требуется смена механизма/измерения.')
add = NL + NL + '## Урок 116. Дозовый lever исчерпан: 0.001 всё равно обрывает длину' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')