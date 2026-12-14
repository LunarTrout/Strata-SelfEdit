import io

NL = chr(10)
add = (NL + NL + '## Урок 66. «Улучшение» missing-метрики оказалось партией' + NL +
       '29202f72d4b2c1d58c9cffd7 (Frobenius 0.05, слой 23) на word_sorting-1 (off): full-suite дал missing=1 против base missing=2, ' +
       'но две дополнительные партии дают missing=1 и missing=3 (984 и 1131 токенов, обе ok false) => разброс 1..3 покрывает base-значение. ' +
       'Вывод: пер-кейс missing-метрика нестабильна между партиями; improvement отозван.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')