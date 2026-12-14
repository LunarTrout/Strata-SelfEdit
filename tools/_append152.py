import io

NL = chr(10)
body = ('Null-edit контроль измерен: адаптер `7bfc535f8a8c9fb907da7379` (все факторы 0.0, правки нет) в том же режиме дал job `e715aee9…`: reject, wins 0, '
        'losses **2**, ties 1, BF 2, 49.4 s (`word_sorting-0` pass 192 → fail **58**; `web_of_lies-0` pass 485 → fail **500**). Это идентично fitted (**2**, '
        '43.0 s), sign-flip (**2**), equal-Frobenius random (**2**) и L3 с F **0.00042** (**2**) ⇒ «losses» в quick_eval не attributable вмешательству: '
        'verdict-метрика шумит на уровне 2 потерь даже при нулевой правке, поэтому и harm-гейт («predicted < шума») был проверен на шумной метрике. '
        'Вывод: до任何其他 сравнений нужны повторности и counted-ноги; одно прогоновое reject/loss ничего не утверждает.')
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(NL + NL + '## Урок 151. Null-edit даёт те же 2 loss: вердикты не attributable' + NL + body + NL)
print('ok')