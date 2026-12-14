from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 128: найден дешёвый passing-инвентарь — 3/3 за 24.5 с (2026-12-13)

`d0eae4429726d90b6937a481` (манифест `short-answer-3`, prompt просит только значение, бюджет 2048): **все три base-ноги pass** (`word_sorting-0` 190 токенов, `dyck_languages-0` 294, `time_arithmetic-1` 556), **24.5 s**, 8178 токенов, budget_wall 0. Против 0/3 и 285 с при бюджете 8192 на тех же кейсах.

**Значение для пайплайна:** это рабочий retention-инвентарь — быстрый (секунды на ногу), со стабильным passing control; из него получаются контрасты (нужна одна падающая нога) и измерение harm без длинных рассуждений. Отправлена candidate-нога на том же bundle: **`924ddb54723cee58ec5b6ccf`** (адаптер `c3b76930…`, baseline_id `d0eae442…`, wait_seconds 0).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))