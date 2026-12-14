import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 313: GDN-ветка технически открыта, но signal-poor — закрыта как нерезультативная
- Повтор `contrast_proposal` на L22-паре (6bf25b96/c93caae2) с target_shift **0.5**,
  magnitude 0.6 → proposal 2081a960: gain 0.603 (инвариантен), applied_relative_shift
  **0.5** (линейно от target_shift), relative_output_shift **0.212** (не изменился).
- Applied shift 0.5 < порога различимости 0.7 (урок 251); для превышения нужен target_shift
  ≥0.8, что повторяет известный шум-паттерн скринов (13 точек закрытия, уроки 300–311) и
  риск harm-гейта без сигнала. Pack/скрин не выполнялись (экономия ресурсов).
- Вывод: GDN-ветка opens technically (capture_decode L22 прошёл без рестарта, factored_targets
  доступны на всех слоях), но первый и второй замер показывают суб-пороговый output-shift ⇒
  класс direction-правок остаётся закрытым и здесь; открытым путём остаётся смена класса
  mechanism'а вне projection-steering либо ресурс на capture-enabled прогон с hidden states.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 313')