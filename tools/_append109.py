import io

NL = chr(10)
body = ('answer-stability.py l13: time_arithmetic-0 — 5 runs, 2 answers, exact_match 0, verdict_stable false (1106↔1655); '
        'web_of_lies-0 — 6 runs, exact_match 5, verdict_stable false; устойчивы только time_arithmetic-1 (4 runs, exact_match 4) '
        'и transfer-пара web_of_lies-0 (2/2). Значит воспроизводим быстрый эффект — точное совпадение на time_arithmetic-1, не агрегат pass/fail.')
add = NL + NL + '## Урок 106. Агрегат pass/fail маскировал случайность; устойчиво exact_match на time_arithmetic-1' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')