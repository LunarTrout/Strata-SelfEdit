import io

NL = chr(10)
add = (NL + NL + '## Урок 81. Analytic-предсказание: alpha=1 полностью снимает компоненту; единицы несопоставимы с шумом 3.6' + NL +
       'analytic_probe (ширина 2048, значения 0.5): omission-адаптер 37cfaba1 — before 0.390191092052605, after 0.0, delta_l2 0.390191092052605; CAA-opposite 9b70bcc7 — before 0.7388425331930218, after 0.0, delta_l2 0.7388425331930218. ' +
       'Оба класса уже REJECT по ratio-гейту => предсказание «нет подтверждения» до прогонов. Порог repeat-шума 3.6082 применим только внутри своего инструмента.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')