import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 282: f31183d0 не отделим на dyck с настоящими gold — counted-триал не отправлен
- Адаптер **f31183d007d06db7f82f21cc** (grounded-финализационный контраст, diff_norm 1.070)
  проскринен на реальных 4925 токенах dyck-gap с настоящими gold-таргетами '11'/'no',
  real vs random × 3 (tools/_screen_dyck_final.py, артефакт
  trials/evolution/dyck-finalization-screen.json): real «11» …/−0.568, «no» −0.317;
  random «11» −0.726/+0.028/−0.597, «no» −0.408/+0.049/−0.678 ⇒ magnitudes и знаки
  перекрываются, separability нет; counted-триал не отправлен.
- Подтверждение правила: diff_norm > порога 0.7 **не гарантирует** вердикт-отделимость
  (уроки 259/266/271/274/280/281). Grounded-пары из финализационного провала — новый
  источник, но пока суб-различим на двух разных префиксах.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 282')