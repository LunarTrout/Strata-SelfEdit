import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 305: web_of_lies (строковый gold) — разница < sd, 9-я точка закрытия
- Адаптер **c50c90fe** × scale 5 на screen-web_of_lies-0 (yes/no — валидные одиночные
  строковые gold), chunk 4096, N=**8**, delta-diff против random той же нормы
  (tools/_screen_wol_gap.py, артефакт trials/evolution/wol-gap-screen.json):
  - real: mean_dd **+0.269**, sd_dd **0.531**
  - random: mean_dd −0.096, sd_dd **0.640**
  ⇒ разница средних ~0.365 меньше sd; отделимости нет; counted-триал не отправлен.
- Итог: **девять независимых точек** (dyck ×3, rare frontier, multistep gap, object_counting
  [метрика не работает на числовых gold], boolean N=8 marginal + N=16 flip, web_of_lies
  строковый gold) при variance-рубке chunk 4096 подтверждают закрытие класса
  direction-правок по критерию урока 250; ресурс counted-триалов не потрачен зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 305')