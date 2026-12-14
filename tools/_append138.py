import io

NL = chr(10)
body = ('Три quick_eval-набора одного 728a5e09 (off): 0/0/3/3 (53.5 s), 0/1/2/3 (65.8 s), 0/2/1/2 с cases_run 5 и stop_reason early_stop_losses '
        '(51.7 s, verdict reject). Ни одна пара не совпадает => вердикт-метрика не различает правки; ранний останов сработал по шуму.')
add = NL + NL + '## Урок 129. Три набора не совпали: вердикт-метрика не различает' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')