import io

NL = chr(10)
add = (NL + NL + '## Урок 89. answer_margin — рабочий локальный критерий в обход fit-пути' + NL +
       'На реальных 1658 токенах word_sorting-0 (comma-формат trials/tokens/ws0-comma.tokens): A 16.1297, B 15.2649, C 13.3685, D 13.8156, top A, margin 0.8648 (run 4c418c0c). ' +
       'Ошибки пути: tokens_file требует абсолютный путь и comma-разделитель; letters только одиночные A-H. analyze_projection_weights отклонён так же, как fit ("No such artifact ... input.f32").' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')