import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 254: инвентарь direction-классов исчерпан; fork-чекпоинты не дают контраста
- Триал **54d10c9b** (capture-enabled) содержит чекпоинты 0–5: base-нога (bare, off)
  ломается на **исполнении** — step 9 assert 'down' (неверно hand-computed expectation в
  check.py), т.е. ошибка вычисления, не выбора операции. Контраст win/loss на общем
  префиксе требует двух веток с разным поведением; bare-ветка провалилась ⇒ флипа нет,
  fork_workspace_trial на этом чекпоинте воспроизведёт both_failed (адаптеров с
  измеренным эффектом >0.7 differential нет — урок 250).
- Итог класса «direction из активаций»: все источники (answer-строки, снапшоты,
  capture-legs) дают generic shift ≤ шума либо дестабилизацию; counted-итог 22 триалов
  = 0 wins. Совпадает с ресёрчем (2511.18284, ACL 2025): magnitude ≠ effect, SV не
  обобщаются на general reasoning.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 254')