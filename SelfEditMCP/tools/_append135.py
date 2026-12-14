import io

NL = chr(10)
body = ('job 584a2a65 (728a5e09, bbeh-hard, off, 6 кейсов): inconclusive — wins 0, losses 0, ties 3, both_failed 3, 53.5 s; '
        'word_sorting-0 tie (192 vs 200, оба «2»), web_of_lies-0 tie (485 vs 305). Исторический net +9 не воспроизвёлся => офлайн-таблица дельт '
        'не предсказывает свежий прогон; адаптер нейтрален.')
add = NL + NL + '## Урок 127. Исторический net +9 не воспроизвёлся (0 wins / 0 losses)' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')