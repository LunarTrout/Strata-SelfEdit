import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 266: grounded-скрин на passing-кейсе dyck — эффект > шума, знак неустойчив
- Новый адаптер **fea9b15db859bf1719b3f32e** (L23 CAA из correct '}]}' vs wrong ')}{]'
  на dyck-формулировке, difference_norm 0.849) проскринен на реальных 4925 токенах
  dyck_languages-0-gap (target '11'), real vs random, 3 повтора
  (tools/_screen_dyck_grounded.py, артефакт trials/evolution/dyck-grounded-screen.json):
  - real: «11» +0.839 / −1.868 / −0.406; «no» +0.395 / −0.909 / −0.316; KL до 0.032
  - random: «11» −0.022 / +0.560 / −0.153
  ⇒ real-magnitude до 1.87 превышает порог различимости 0.7 (урок 251) и.random
  (≤0.56), но знак плавает между идентичными прогонами ⇒ устойчивость не доказана.
- Отличие от урока 259 (CAA из answer-строк на fail-кейсе = чистый шум): здесь эффект
  больше random-контроля, т.е. grounded pos/neg на passing-кейсе даёт измеримый сдвиг.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 266')