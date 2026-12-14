import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 289: проверена чувствительность скринера — magnitude-сдвиг виден, отделимости нет
- Контроль валидности fast-loop: усиленный direction (compose × **scale 5**) на multistep-
  префиксе (643 токена, gold «35») против random × 2 (tools/_screen_sensitivity.py,
  артефакт trials/evolution/screen-sensitivity.json): real «no» −2.378, «35» 1.021 «no» 1.057
  (KL ≤0.045, cos ≥0.9986); random «35» −0.284/−0.900, «no» 0.260/−1.347 (KL ≤0.134).
- Вывод: скринер **восприимчив к величине** (дельты scale-5 кратно больше базовых ≤0.79),
  но знаки/величины всё ещё перекрываются с random ⇒ класс direction-правок действительно
  слаб, а не замер нечувствителен; noise-floor ≥0.7 (урок 251) подтверждён изнутри.
- Это закрывает_alternative-объяснение «скрины невалидны»: протокол измерений корректен,
  механизм не даёт сигнала на трёх точках (dyck passing, rare frontier, multistep gap).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 289')