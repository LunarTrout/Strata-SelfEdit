import io

NL = chr(10)
body = ('answer-stability.py для frob002: time_arithmetic-0 — 2 runs, distinct_answers 2, exact_match 0, verdict_stable false (1428↔1968); '
        'word_sorting-0 — verdict_stable true (58↔88), exact_match 0. Вердикт-стабильность != точное совпадение; отсев требует exact_match или устойчивый вердикт в >=2 повторах.')
add = NL + NL + '## Урок 105. Инструмент стабильности ответов отделил flip от стабильного fail' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')