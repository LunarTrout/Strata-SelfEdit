import io

NL = chr(10)
body = ('screen-verdict.py: frob002-ta1-r1 vs base-ta1-check -> gain 0, REJECT_insufficient_runs; l13-mt-two vs base-mt-two -> gain 1 (web_of_lies-0), REJECT_insufficient_runs (base cached). '
        'Грабля исправлена минимально: len() на int -> TypeError; заменено на runs >= 2. Оба случая затем не подтвердились в counted-харнессе.')
add = NL + NL + '## Урок 108. Вердикт-инструмент отсева работает на известных парах' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')