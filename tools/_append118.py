import io

NL = chr(10)
body = ('truncation-guard.py 0.5 по сохранённым job-результатам: 2d215eb5 word_sorting-0 1166->538 (0.461, tie); '
        '3e632229 boardgame_qa-1 2254->1038 (0.461, loss); 53ee43d5 word_sorting-0 3429->487 (0.142, tie). '
        'Обрыв длины — отдельный механизм вреда, измеримый до counted-триала.')
add = NL + NL + '## Урок 114. Guard обрыва длины как пред-прогонный критерий' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')