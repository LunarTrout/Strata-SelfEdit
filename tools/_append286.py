import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 286: 5 повторов f31183d0 — устойчивость не скрыта шумом, mean ≈ 0
- Скрин адаптера **f31183d0** (grounded-финализационный контраст, diff_norm 1.070) на
  реальных 4925 токенах dyck-gap с gold '11'/'no', real vs random × **5** повторов
  (tools/_screen_dyck_final5.py, артефакт trials/evolution/dyck-finalization-screen5.json):
  - real «11»: −0.86/+1.71/−1.05/+0.34/−0.19 → mean **−0.01**, stable_sign False
  - real «no»: −1.09/+0.38/−0.95/+0.20/−0.21 → mean **−0.336**, stable_sign False
  - random «11»: −0.66/−0.24/+0.01/+0.85/+0.49 → mean +0.09; random «no»: mean −0.004
  ⇒ средние близки к нулю и к random, знаки неустойчивы; counted-триал не отправлен.
- Вывод: эффект не подавлен шумом выборки — он отсутствует; diff_norm 1.07 (> порога 0.7)
  снова не предсказал вердикт-отделимость (уроки 259/266/271/274/280–285).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 286')