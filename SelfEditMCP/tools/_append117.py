import io

NL = chr(10)
body = ('job d1310b0d (8c8d7e9c, bbeh-hard, off, 4 кейса): inconclusive — wins 0, losses 1, ties 1, both_failed 2, 39.2 s, RAM 8.07 GB; '
        'word_sorting-0 base passed (192) -> candidate failed (56). Тот же паттерн у l23 Frobenius 0.02 (job 802df71d): loss там, где base проходил, выигрышей нет.')
add = NL + NL + '## Урок 113. Два независимых адаптера дают один и тот же паттерн потери' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')