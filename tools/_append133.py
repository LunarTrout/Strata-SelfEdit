import io

NL = chr(10)
body = ('predict-quick-eval.py с тремя правилами по всем job-результатам: ratio 35/33 (0.515), shrink_any 29/39 (0.426), '
        'flip_answer 30/38 (0.441). Лучший — исходный ratio; расширение правила lowers точность => эвристики длины не являются гейтом; '
        'предсказание требует измеренной разности на идентичном входе.')
add = NL + NL + '## Урок 125. Три эвристики длины дают 0.43–0.52: ни одна не гейт' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')