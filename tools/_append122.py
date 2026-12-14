import io

NL = chr(10)
body = ('job 4c87f8db (699ccbe3, scale -1, bbeh-hard, off, 4 кейса): inconclusive, wins 0 / losses 1 / ties 1 / BF 2, 41.7 s; '
        'word_sorting-0 base passed 192 -> candidate failed 103 (ratio 0.536). Пятый инстанс (0.05/0.02/0.005/0.001/-1) — один паттерн: '
        'loss там, где base проходил. Канал output-правок на layer 23 закрыт по механизму.')
add = NL + NL + '## Урок 117. Знак не рычаг: пятый инстанс тот же паттерн' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')