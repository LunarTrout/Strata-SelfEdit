import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 288: скрин на genuine-gap кейсе multistep — random ≫ real, сигнала нет
- Токенизирован multistep_arithmetic-0 (1247 симв → **643 токена**, gold «35») и проскринен
  compose-адаптер **7adb370f** (Frobenius 0.159, rank 2) против random той же суммарной
  нормы × 3 (tools/_screen_compose_ms.py, артефакт
  trials/evolution/compose-multistep-screen.json): real «35» …/−0.249, «no» 0.785
  (KL ≤0.089); random «35» 0.216/−0.634/**2.257**, «no» −0.507/−0.174/**2.605**
  ⇒ random кратно больше real, отделимости нет; counted-триал не отправлен.
- Значение: первый скрин на кейсе с систематическим провалом base (genuine gap, урок 263)
  подтверждает, что direction-праки не флипают даже этот класс провалов; правило уроков
  259/282–287 повторено на новой точке (dyck passing + rare frontier + multistep gap).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 288')