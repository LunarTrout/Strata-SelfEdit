import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 300: multi-task усреднение grounded-пар — не отделимо (7-я точка)
- Новый конструktивный шаг: усреднение пар из **двух задач** (dyck correct '}]}' +
  rare finalization success как positives; dyck wrong ')}{]' + rare timeout-without-save
  как negatives) → адаптер **574862702f61f12128a20bde**, difference_norm **0.650**.
- Скрин прямой delta-diff метрикой (delta_gold−delta_alt) на dyck-gap, chunk **4096**,
  N=**8**, scale 5 без flip, против random той же нормы
  (tools/_screen_multitask_dd.py, артефакт trials/evolution/multitask-delta-diff.json):
  - real: mean_dd **−0.054**, sd_dd **0.568**, значения −0.65/0.78/−0.47/0.39/−0.20/−0.81/0.10/0.42
  - random: mean_dd +0.232, sd_dd **0.435**, значения 0.47/−0.19/0.61/−0.37/0.60/−0.15/0.77/0.11
  ⇒ разница средних ~0.29 меньше pooled sd ~0.50; знак плавает внутри плеча; отделимости нет.
- Итог: семь независимых точек (dyck ×3 адаптера включая multi-task, rare frontier,
  multistep gap, прямая дифференциальная метрика) при сниженном шуме подтверждают закрытие
  класса direction-правок по критерию урока 250; counted-триалы не отправлены.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 300')