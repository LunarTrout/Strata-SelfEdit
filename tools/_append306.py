import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 306: case-native grounded контраст web_of_lies — не отделим (10-я точка)
- Новый конструktивный шаг: grounded-пары **нативно для кейса** (head web_of_lies-0 +
  'Answer: yes' vs 'Answer: no', probe L23) → адаптер **9e907458d3eae666988ab9f9**,
  difference_norm **0.447**. Скрин delta-diff на screen-web_of_lies-0, chunk 4096, N=**8**,
  против random той же нормы (tools/_screen_wol_native.py, артефакт
  trials/evolution/wol-native-screen.json):
  - real: mean_dd **−0.027**, sd_dd **0.394**
  - random: mean_dd −0.053, sd_dd **0.533**
  ⇒ разница средних ~0.03 ≪ sd; отделимости нет; counted-триал не отправлен.
- Итог: **десять независимых точек** (dyck ×3, rare frontier, multistep gap,
  object_counting [метрика не работает на числовых gold], boolean N=8/N=16, web_of_lies
  ×2 включая case-native) подтверждают закрытие класса direction-правок по критерию
  урока 250; ресурс counted-триалов не потрачен зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 306')