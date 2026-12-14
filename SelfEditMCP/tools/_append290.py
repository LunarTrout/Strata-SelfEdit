import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 290: scale-5 финализационный контраст отделим по величине, но не gold-специфичен
- Адаптер **f31183d0** × **scale 5** на dyck-gap (4925 токенов, gold '11'/'no') против
  random той же нормы × 2 (tools/_screen_scale5_final.py, артефакт
  trials/evolution/scale5-finalization-screen.json):
  - real «11»: −1.989 / −0.671; «no»: −0.771 / −0.510 (KL ≤0.049, cos ≥0.9996)
  - random «11»: +0.227 / −0.046; «no»: +0.124 / +0.082
  ⇒ величина real кратно больше random и знак стабилен между 2 прогонами — первый punt в
    окне, где effect отделим от control по magnitude; **но оба таргета падают вместе**,
  t.e. это generic downward shift, а не сдвиг к gold '11' ⇒ counted-триал не отправлен
  (ожидаемый вред, не улучшение).
- Вывод: чувствительность скринера подтверждена изнутри (урок 289), дефицит — не измерение,
  а отсутствие direction, который двигает gold ПРОТИВ альтернативы (правило урока 250).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 290')