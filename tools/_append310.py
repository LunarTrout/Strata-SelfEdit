import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 310: case-native boolean-контраст '(A)' vs '(E)' — не отделим (12-я точка)
- Новый конструktивный шаг: grounded-пары **нативно для genuine-gap кейса** boolean_expressions-0
  (gold '(A)' против фактической ошибки base '(E)', probe L23) → адаптер
  **2e8ca48fab4b81730b3ab2d9**, difference_norm **0.353**. Скрин delta-diff на его префиксе
  (1614 токенов), chunk 4096, N=**8**, против random той же нормы
  (tools/_screen_bool_native.py, артефакт trials/evolution/bool-native-screen.json):
  - real: mean_dd **−0.417**, sd_dd **3.082**
  - random: mean_dd +0.428, sd_dd **2.311**
  ⇒ разница средних ~0.85 при sd 2.3–3.1; отделимости нет; counted-триал не отправлен.
- Итог: **двенадцать независимых точек** (L23 ×11 включая case-native для dyck/wol/boolean
  и пул, L19 отклонён валидацией) подтверждают закрытие класса direction-правок по критерию
  урока 250; ресурс counted-триалов не потрачен зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 310')