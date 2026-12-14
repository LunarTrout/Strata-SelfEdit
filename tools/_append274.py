import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 274: decode-time контраст двух адаптеров — суб-пороговый сдвиг, не отделим
- Механизм: два `capture_decode` на одном префиксе dyck (200 токенов, position 200, L23)
  с разными не-вредными адаптерами (5a6aff41 → ран 5aecefa6; f45995e3 → ран 1b9ab597),
  затем `contrast_proposal(source=5aecefa6/decode.before.f32, donor=1b9ab597/…)` →
  proposal 76001b5c: gain **0.543**, relative_output_shift **0.263** (< порога 0.7).
- Точечный скрин (tools/_screen_decode_contrast.py, артефакт
  trials/evolution/decode-contrast-screen.json), real vs random × 2: real «11» −0.223/+0.437
  (знак плавает), random −0.398 + один обрыв fast-loop ⇒ separability нет, как и
  предсказано суб-пороговым shift; counted-триал не отправлен.
- Значение: decode-time разница между двумя адаптерами — слабый источник direction
  (в contrast с prefill-эффектом 399d5b2f, где shift был 1.11, но real-дельты 0.03–0.33
  против random до 1.30, урок 271). Оба варианта отклонены дешёвым скрином.
- Грабля: fast-loop иногда падает с traceback на длинных токенах (обрыв второго плеча) —
  need retry, не считать провалом механизма.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 274')