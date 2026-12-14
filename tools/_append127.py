import io

NL = chr(10)
body = ('job ea4acf58 (096ad1ec, bbeh-hard, off, 4 кейса): inconclusive, wins 0 / losses 1 / ties 1 / BF 2, 39.2 s; word_sorting-0 base passed '
        '(192, tail «2») -> candidate failed (292, tail «Final answer: 12»). Офлайн-рост произведённого ответа 0.529->0.765 был артефактом выборки строк.')
add = NL + NL + '## Урок 121. Ответ-produced-rate не предсказал вердикт (артефакт выборки)' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')