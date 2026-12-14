import io

NL = chr(10)
body = ('predict-quick-eval.py ретроспективно: 35 совпадений / 33 расхождений (точность 0.515) по набору loss-кейсов; '
        'примеры: f83dd3c4 predicted [word_sorting-0]=actual, f254d890 [boardgame_qa-1]=actual; расхождение f4fd1dd3 predicted [] при actual [web_of_lies-1]. '
        'Порог ratio 0.6 недостаточен как гейт; нужно учитывать кейсы без base_passed и обрыв по max_tokens.')
add = NL + NL + '## Урок 123. Predictive accuracy 0.515 — предиктор не готов как гейт' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')