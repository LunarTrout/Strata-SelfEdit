import io

NL = chr(10)
add = (NL + NL + '## Урок 80. Внутри-кейсовый класс: гейт не вырожден, но всё равно REJECT' + NL +
       'word_sorting-1 (официальный prompt): pooled opposite difference_norm 0.604259 против within-пар 1.113379 и 0.478523 => ratios 0.5427 / 1.2628, median 1.2628, вердикт REJECT_within_class_dominates. ' +
       'Первый случай, когда opposite > одного within-контроля => гейт различает, но класс всё равно отсеялся до прогонов (0 GPU).' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')