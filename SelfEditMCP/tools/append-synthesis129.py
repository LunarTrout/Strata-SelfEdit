from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 129: первый информативный парный результат — retention сохранена, токены −187 (2026-12-13)

`924ddb54723cee58ec5b6ccf` (адаптер `c3b76930…`, bundle `3289d46e…`, baseline_id `d0eae442…`): **3 пары, все tie («both passed»)**, `comparable: 3`, `tokens_saved_on_joint_pass = 187` из 189 общих, proof подтверждён на candidate-ногах, **49.9 s**, 16561 токенов, budget_wall 0.

**Значение:** это первый замер в инвентаре, где обе ноги сравнимы — retention не сломана, а стоимость jointly-passed ног снизилась на ~1%. Раньше такие прогоны давали `comparable: 0` (все both_failed) и не имели сигнала вообще.

Метод-итог: короткий промпт + бюджет 2048 превращает «неизмеримо» в «измеримо за 50 с»; дальше масштабировать на больший passing-набор и сравнивать одиночную против составной правки при равном бюджете.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))