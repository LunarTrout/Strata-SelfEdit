import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 297: прямой gold-vs-alternative дифференциал не отделим (5-я точка)
- Метрика урока 250 в чистом виде: delta('11') − delta('no') при chunk **4096**, N=**8**,
  адаптер **f31183d0** × scale5 flip на dyck-gap против random той же нормы
  (tools/_screen_delta_diff.py, артефакт trials/evolution/delta-diff-chunk4k.json):
  - real: mean_dd **−0.074**, sd_dd **0.350**, значения 0.23/−0.08/−0.61/−0.41/0.22/−0.04/0.39/−0.30
  - random: mean_dd −0.123, sd_dd **0.551**, значения −0.45/0.66/−0.34/0.45/−0.34/−0.98/0.34/−0.32
  ⇒ разница средних ~0.05 ≪ sd; знак плавает внутри плеча; отделимости нет.
- Итог: пять независимых замеров (dyck ×2 адаптера, rare frontier, multistep gap, прямой
  дифференциал) при сниженном шумовом поле подтверждают закрытие класса direction-правок;
  counted-триалы не отправлены, ресурсы не потрачены зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 297')